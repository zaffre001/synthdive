"""Map local WAVs and built-in patches to notes. WAVs are cached for one render."""
from dataclasses import dataclass
import math
from pathlib import Path
import re
import subprocess
import sys
import wave

import numpy as np

from .audio import RATE, Memo, convolve, measure
from .engine import fields, hz, number
from .house import PATCHES, patch
from .instruments import envelope, interpolate
from .nonghyeon import Nonghyeon, bend, shape_pluck

MODES = ("classic", "loop", "stretch")
KEY = re.compile(r"([A-G])([#b]?)(maj(?:or)?|min(?:or)?|m)?", re.I)


def _bounds(spec, frames, rate):
    seconds = frames / rate
    first = round(number(spec, "start", 0, seconds, 0)*rate)
    last = round(number(spec, "end", 0, seconds, seconds)*rate)
    if not .005*rate <= last-first <= 60*rate:
        raise ValueError("Sample region from start to end must last 0.005 to 60 seconds")
    return first, last


def read_region(path, spec):
    """Read only the selected frames, in the same PCM scale as the instrument banks."""
    if path.suffix.lower() != ".wav" or not path.is_file():
        raise ValueError(f"Expected a local WAV file: {path}")
    try:
        with wave.open(str(path), "rb") as wav:
            channels, width, rate, frames = wav.getparams()[:4]
            floating = hasattr(wav, "getformat") and wav.getformat() == wave.WAVE_FORMAT_IEEE_FLOAT
            if channels not in (1, 2) or width not in (1, 2, 3, 4) or not 8000 <= rate <= 192000:
                raise ValueError("Expected mono or stereo PCM WAV, 8–192 kHz")
            first, last = _bounds(spec, frames, rate)
            wav.setpos(first)
            data = wav.readframes(last-first)
    except (wave.Error, EOFError, RuntimeError) as exc:
        raise ValueError(f"Invalid PCM WAV: {path}") from exc
    if len(data) != (last-first)*channels*width:
        raise ValueError(f"Truncated WAV: {path}")
    if floating:
        if width != 4:
            raise ValueError("Expected 32-bit float WAV")
        pcm = np.frombuffer(data, "<f4")*32768
        if not np.all(np.isfinite(pcm)):
            raise ValueError("Invalid float WAV")
    elif width == 1:
        pcm = (np.frombuffer(data, 'u1').astype(np.int16)-128)*256
    elif width == 3:
        octets = np.frombuffer(data, 'u1').reshape(-1, 3)
        pcm = octets @ np.array([1, 256, 65536], dtype=np.int32)
        pcm = ((pcm ^ 0x800000)-0x800000).astype(np.float32)/256
    else:
        pcm = np.frombuffer(data, f'<i{width}')
        if width == 4:
            pcm = pcm.astype(np.float32)/65536
    sound = pcm.reshape(-1, channels)
    return (sound[::-1] if spec.get("reverse") else sound), rate


def filename_hints(path):
    """Filename tags are hints, never measurements or instructions to retune."""
    tags = re.split(r"[_\s.()\-]+", path.stem)
    named = [int(m[1]) for tag in tags if (m := re.fullmatch(r"(\d{2,3})bpm", tag, re.I))]
    plain = [int(tag) for tag in tags if re.fullmatch(r"[1-9]\d{1,2}", tag)]
    tempos = {n for n in named or plain if 30 <= n <= 300}
    keys = []
    for i, tag in enumerate(tags):
        match = KEY.fullmatch(tag)
        if match:
            if not match[3] and i+1 < len(tags) and re.fullmatch(r"maj(?:or)?|min(?:or)?", tags[i+1], re.I):
                tag += tags[i+1]
            keys.append(tag)
    return {"bpm": next(iter(tempos)) if len(tempos) == 1 else None, "key": keys[-1] if keys else None}


def key_shift(source, target):
    """Move the tonic by the nearest chromatic interval without changing the scale."""
    def parse(tag):
        match = KEY.fullmatch(tag) if isinstance(tag, str) else None
        if not match:
            raise ValueError("Expected source_key and key such as C, F#m or Bbmaj")
        letter, accidental, scale = match.groups()
        tonic = "C D EF G A B".index(letter.upper()) + {"": 0, "#": 1, "b": -1}[accidental.lower()]
        minor = None if not scale else scale != "M" and not scale.lower().startswith("maj")
        return tonic, minor

    start, before = parse(source)
    end, after = parse(target)
    if before is not None and after is not None and before != after:
        raise ValueError("Transposition cannot change between major and minor")
    return (end-start+6) % 12 - 6


def detect_pitch(sound, rate):
    """Estimate a stable fundamental across loud frames using normalized autocorrelation."""
    size = min(len(sound), round(.1*rate))
    if size < .02*rate:
        return None
    # Pick one channel per frame, so out-of-phase stereo doesn't cancel.
    frames = np.lib.stride_tricks.sliding_window_view(sound, size, axis=0)[::size//2]
    energy = np.einsum("ijk,ijk->ij", frames, frames, dtype=float)/size
    loudness = energy.max(axis=1)
    pitches = []
    for i in np.argsort(-loudness)[:12]:
        if loudness[i] < max(1e-6, .01*loudness.max()):
            break
        x = frames[i, energy[i].argmax()].astype(float)
        x -= x.mean()
        power = np.r_[0, np.cumsum(x*x)]
        if power[-1] < 1e-6:
            continue
        spectrum = np.fft.rfft(x, 2*size)
        corr = np.fft.irfft(abs(spectrum)**2)[:size]
        # Compare equal spans at each lag, allowing a decaying one-shot.
        corr *= 2/np.maximum(1e-9, power[:0:-1] + power[-1]-power[:-1])
        lags = np.arange(max(2, int(rate/2000)), min(size//2, round(rate/30))+1)
        peaks = lags[(corr[lags] > corr[lags-1]) & (corr[lags] >= corr[lags+1])]
        if not len(peaks):
            continue
        a, b, c = corr[peaks-1], corr[peaks], corr[peaks+1]
        offset = .5*(a-c)/(a-2*b+c)
        height = b + .25*(c-a)*offset
        if height.max() >= .75:
            i = np.argmax(height >= .95*height.max())
            pitches.append(rate/(peaks[i]+offset[i]))
    if not pitches:
        return None
    median = float(np.median(pitches))
    close = np.abs(12*np.log2(np.array(pitches)/median)) < .5
    if close.sum() < .7*len(pitches):
        return None
    return round(median, 4)


def analyze_sample(path, *, start=0, end=None):
    from .parts import name
    path = Path(path)
    sound, rate = read_region(path, {"start": start, **({} if end is None else {"end": end})})
    root = detect_pitch(sound, rate)
    midi = 69 + 12*math.log2(root/440) if root else None
    return {**measure(sound, rate), "path": str(path.resolve()), "filename_hints": filename_hints(path),
            "root_hz": root, "root_note": name(round(midi)) if root else None,
            "detune_cents": round(100*(midi-round(midi)), 2) if root else None}


def stretch(sound, length):
    """Anchor sharp attacks to the new timeline before stretching each interval."""
    if length == len(sound):
        return sound
    block = RATE//400
    bins = len(sound)//block
    marks = [0]
    if bins >= 40:
        chunks = sound[:bins*block].reshape(bins, -1)
        energy = np.einsum("ij,ij->i", chunks, chunks)
        previous = np.lib.stride_tricks.sliding_window_view(energy, 4)[:-1].max(axis=1)
        rises = np.flatnonzero(energy[4:] > np.maximum(8*previous, .002*energy.max())) + 4
        for i in rises:
            point = int(i)*block
            if min(point-marks[-1], len(sound)-point)*min(1, length/len(sound)) >= .04*RATE:
                marks.append(point)
    if len(marks) == 1:
        return stretch_interval(sound, length)
    out = np.empty((length, sound.shape[1]))
    left = 0
    for start, end in zip(marks, marks[1:]+[len(sound)]):
        right = round(end*length/len(sound))
        out[left:right] = stretch_interval(sound[start:end], right-left)
        # Approach the original cut from its quiet side.
        fade = min(RATE//500, right-left, end-start)
        out[right-fade:right] += (sound[end-fade:end]-out[right-fade:right])*np.linspace(0, 1, fade)[:, None]
        left = right
    return out


def stretch_interval(sound, length):
    """Waveform-similarity overlap-add. Both channels follow the same grain offsets."""
    hop = min(RATE//50, len(sound)//3, length//3)
    if hop < 2:
        raise ValueError("Sample too short to stretch at this pitch")
    overlap = .5 - .5*np.cos(np.linspace(0, np.pi, hop))[:, None]
    out = np.empty((length, sound.shape[1]))
    out[:2*hop] = sound[:2*hop]
    for pos in range(hop, length-hop, hop):
        count = min(2*hop, length-pos)
        expected = min(len(sound)-count, round(pos*(len(sound)-2*hop)/(length-2*hop)))
        lo = max(hop, expected-hop//2)
        hi = min(len(sound)-count, max(lo, expected+hop//2))
        # Correlate a downsampled overlap, then refine to single-frame precision.
        old = out[pos:pos+hop]
        channel = np.argmax(np.sum(old*old, axis=0))
        ref = old[:, channel]
        block = sound[lo:hi+hop, channel]
        stride = max(1, hop//200)
        corr = np.correlate(block[::stride], ref[::stride], "valid")
        offsets = np.arange(len(corr))*stride
        valid = offsets <= hi-lo
        power = np.r_[0, np.cumsum(block*block)]
        energy = power[offsets[valid]+hop] - power[offsets[valid]]
        best = lo + offsets[valid][np.argmax(corr[valid]/np.sqrt(energy+1e-12))]
        first, last = max(lo, best-stride+1), min(hi, best+stride-1)
        index = first + np.argmax(np.correlate(sound[first:last+hop, channel], ref, "valid"))
        grain = sound[index:index+count]
        old += (grain[:hop]-old)*overlap
        out[pos+hop:pos+count] = grain[hop:]
    return out


def repeat(sound, length):
    """Smooth loop boundaries without shortening the period of a drum loop."""
    if length <= len(sound):
        return sound[:length]
    fade = min(len(sound)//4, RATE//500)
    ramp = np.linspace(0, 1, fade)[:, None]
    sound[-fade:] += (sound[:fade][::-1]-sound[-fade:])*ramp
    return np.tile(sound, (math.ceil(length/len(sound)), 1))[:length]


def antialias(sound, step, count):
    """Remove partials that would fold below Nyquist when playing faster."""
    half = min(256, math.ceil(20*step))
    sound = sound[:int(count*step)+half+3]
    kernel = np.sinc(np.arange(-half, half+1)*.94/step)*np.hanning(2*half+1)
    kernel /= kernel.sum()
    filtered = np.empty_like(sound, dtype=np.float32)
    for channel in range(sound.shape[1]):
        x = np.pad(sound[:, channel], half, mode="reflect")
        filtered[:, channel] = convolve(x, kernel, "valid")
    return filtered


@dataclass
class Note:
    sound: np.ndarray
    step: float
    mode: str
    pitch: float = 440
    nonghyeon: Nonghyeon | None = None
    pluck_response: bool = False
    gain: float = 1
    memo: Memo | None = None

    @property
    def frames(self):
        return round(len(self.sound)/self.step)

    def play(self, held, tail, velocity, attack):
        length = held + tail
        positions = None
        if self.nonghyeon and self.mode != "classic":
            # Read enough of the source for a faster bend before looping or stretching.
            positions = self.nonghyeon.positions(length, self.pitch)
            length = math.ceil(positions[-1])+1
        count = self.frames if self.mode == "stretch" else min(length, self.frames)
        if self.step == 1:
            sound = self.sound[:count].astype(float)/32768
        elif self.memo is not None:
            # A sampler part returns to the same few pitches and lengths.
            sound = self.memo.get((id(self.sound), self.step, count), lambda: self.transposed(count))
        else:
            sound = self.transposed(count)
        if self.mode == "loop":
            sound = repeat(sound, length)
        elif self.mode == "stretch":
            sound = stretch(sound, length)
        if positions is not None:
            sound = bend(sound, positions)
        sound = envelope(sound, held, tail, velocity, attack)
        if self.gain != 1:
            sound *= self.gain
        if self.nonghyeon and self.mode == "classic":
            # In classic mode the one-shot's decay follows the speed of the string.
            sound = bend(sound, self.nonghyeon.positions(len(sound), self.pitch))
        if self.pluck_response:
            shape_pluck(sound, velocity)
        if self.nonghyeon or self.pluck_response:
            # A falling bend may end before reaching the source's own fade.
            fade = min(len(sound)//2, round(.0049*RATE))
            if fade:
                sound[-fade:] *= np.linspace(1, 0, fade)[:, None]
        return sound

    def transposed(self, count):
        source = self.sound
        if self.step > 1:
            source = antialias(source, self.step, count)
        # Bound temporary cubic interpolation arrays even for long stereo loops.
        sound = np.empty((count, self.sound.shape[1]))
        for start in range(0, count, RATE):
            chunk = sound[start:start+RATE]
            pos = np.arange(start, start+len(chunk))*self.step
            first = max(0, int(pos[0])-1)
            chunk[:] = interpolate(source[first:int(pos[-1])+3], pos-first)
        return sound


def sample_spec(specs, name):
    """Keep explicit names authoritative, including WAVs named after a built-in."""
    if isinstance(name, str):
        if name in specs:
            return specs[name]
        if name in PATCHES:
            return {"builtin": name}
    raise ValueError("sample must name an entry in samples or a built-in sampler patch")


class Sampler:
    def __init__(self, specs, base_dir, output):
        if not isinstance(specs, dict):
            raise ValueError("samples must be an object of named samples")
        self.specs = specs
        self.loaded = {}
        self.memo = Memo(128 << 20)
        self.roots = {}
        self.nonghyeon = {}
        self.base = Path(base_dir)
        self.output = Path(output).resolve() if output is not None else None
        for name, spec in specs.items():
            try:
                fields(spec, "file builtin root transpose tune_cents gain_db mode start end reverse nonghyeon pluck_response")
                if not isinstance(name, str) or not name.strip():
                    raise ValueError("Expected a sample name")
                if "builtin" in spec:
                    if "file" in spec:
                        raise ValueError("choose only one of file or builtin")
                    if not isinstance(spec["builtin"], str) or spec["builtin"] not in PATCHES:
                        raise ValueError("builtin must name a built-in sampler patch")
                elif not isinstance(spec.get("file"), str) or not spec["file"].strip():
                    raise ValueError("file must be a WAV path")
                if type(spec.get("reverse", False)) is not bool:
                    raise ValueError("reverse must be a boolean")
                if spec.get("mode", "classic") not in MODES:
                    raise ValueError(f"mode must be one of {MODES}")
                if spec.get("root", "auto") != "auto":
                    hz(spec["root"])
                number(spec, "transpose", -36, 36, 0)
                number(spec, "tune_cents", -100, 100, 0)
                number(spec, "gain_db", -30, 30, 0)
                self.nonghyeon[name] = Nonghyeon.parse(spec.get("nonghyeon", "off"))
                if type(spec.get("pluck_response", False)) is not bool:
                    raise ValueError("pluck_response must be a boolean")
                if self.output is not None and "file" in spec:
                    path = self.base/spec["file"]
                    if path.resolve() == self.output or (self.output.exists() and path.exists()
                                                          and path.samefile(self.output)):
                        raise ValueError("Output would overwrite a source sample")
            except ValueError as exc:
                raise ValueError(f"samples.{name}: {exc}") from exc

    def note(self, event):
        name = event.get("sample")
        spec = sample_spec(self.specs, name)
        builtin = spec.get("builtin")
        mode = event.get("mode", spec.get("mode", "classic"))
        if mode not in MODES:
            raise ValueError(f"mode must be one of {MODES}")
        gesture = Nonghyeon.parse(event["nonghyeon"]) if "nonghyeon" in event else self.nonghyeon.get(name)
        pluck = event.get("pluck_response", spec.get("pluck_response", False))
        if type(pluck) is not bool:
            raise ValueError("pluck_response must be a boolean")
        if name not in self.loaded:
            try:
                if builtin:
                    source = patch(builtin)
                    first, last = _bounds(spec, len(source), RATE)
                    region = source[first:last]
                    self.loaded[name] = (region[::-1] if spec.get("reverse") else region), RATE
                else:
                    self.loaded[name] = read_region(self.base/spec["file"], spec)
            except (ValueError, OSError) as exc:
                raise ValueError(f"samples.{name}: {exc}") from exc
            if sum(x.nbytes for x, _ in self.loaded.values()) > 256*1024**2:
                raise ValueError("Exceeded 256 MiB of decoded samples")
        sound, rate = self.loaded[name]
        semitones = number(event, "transpose", -36, 36, spec.get("transpose", 0))
        cents = number(event, "tune_cents", -100, 100, spec.get("tune_cents", 0))
        ratio = 2**((semitones + cents/100)/12)
        root = spec.get("root", PATCHES.get(builtin, {}).get("root", "auto"))
        if "pitch" in event:
            if root == "auto":
                if name not in self.roots:
                    self.roots[name] = detect_pitch(sound, rate)
                root = self.roots[name]
                if root is None:
                    raise ValueError(f"samples.{name}: no stable pitch, specify root or use transpose")
            pitch = hz(event["pitch"])
            ratio *= pitch/hz(root)
        else:
            # Without a target, never require pitch detection for relative playback.
            pitch = 440 if root == "auto" else hz(root)
        note = Note(sound, rate/RATE * ratio, mode, pitch*2**(semitones/12), gesture, pluck,
                    gain=10**(spec.get("gain_db", 0)/20), memo=self.memo)
        if note.frames < 6 or (mode == "stretch" and note.frames > RATE*120):
            raise ValueError("Sample at this pitch is too short or too long to process")
        return note


def sample_score(path, *, start=0, end=None, reverse=False, root="auto", pitch=None,
                 transpose=0, tune_cents=0, mode=None, duration=None, stretch=None,
                 source_bpm=None, bpm=None, source_key=None, key=None, attack=.0004, release=0,
                 nonghyeon=None, pluck_response=False):
    """Build an editable, single-event score with an absolute source path."""
    path = Path(path).resolve()
    if key is not None:
        if pitch is not None or root != "auto" or transpose != 0:
            raise ValueError("Use key without pitch, root or transpose")
        if source_key is None:
            source_key = filename_hints(path)["key"]
        transpose = key_shift(source_key, key)
    elif source_key is not None:
        raise ValueError("source_key requires a target key")
    spec = dict(file=str(path), start=start, reverse=reverse, root=root,
                transpose=transpose, tune_cents=tune_cents)
    if end is not None:
        spec["end"] = end
    timing = sum(x is not None for x in (duration, stretch, bpm))
    if timing > 1:
        raise ValueError("Choose only one of duration, stretch or bpm")
    if source_bpm is not None and bpm is None:
        raise ValueError("source_bpm requires a target bpm")
    if mode is None:
        mode = "stretch" if timing or key is not None else "classic"
    if mode != "stretch" and (stretch is not None or bpm is not None):
        raise ValueError("stretch and bpm require stretch mode")
    if mode == "loop" and duration is None:
        raise ValueError("loop requires duration")
    spec["mode"] = mode
    event = dict(voice="sampler", sample="source", attack=attack, release=release)
    if nonghyeon is not None:
        event["nonghyeon"] = nonghyeon
    if type(pluck_response) is not bool:
        raise ValueError("pluck_response must be a boolean")
    if pluck_response:
        event["pluck_response"] = True
    if pitch is not None:
        event["pitch"] = pitch
    sampler = Sampler({"source": spec}, ".", None)
    note = sampler.note(event)
    if sampler.roots:
        spec["root"] = sampler.roots["source"]
    sound, rate = sampler.loaded["source"]
    if bpm is not None:
        if source_bpm is None:
            source_bpm = filename_hints(path)["bpm"]
        original = number({"source_bpm": source_bpm}, "source_bpm", 30, 300)
        stretch = original/number({"bpm": bpm}, "bpm", 30, 300)
    if duration is None:
        if mode == "stretch":
            factor = 1 if stretch is None else number({"stretch": stretch}, "stretch", .1, 10)
            duration = len(sound)/rate * factor
        else:
            duration = note.frames/RATE
    held = number({"duration": duration}, "duration", .001, 120)
    tail = number(event, "release", 0, 12)
    number(event, "attack", 0, 10)
    event["duration"] = held
    return dict(kind="sfx", length=max(.01, held+tail), samples={"source": spec}, events=[event])


def record_sample(path, seconds, *, device=None):
    """Capture a bounded, unnormalized microphone take. Never invoked from a score."""
    path = Path(path)
    seconds = number({"seconds": seconds}, "seconds", .05, 60)
    if path.suffix.lower() != ".wav" or path.exists():
        raise ValueError("Recording needs a new .wav path")
    if sys.platform == "darwin":
        backend, source = "avfoundation", ":" + (device or "default")
    elif sys.platform.startswith("linux"):
        backend, source = "alsa", device or "default"
    elif sys.platform == "win32" and device:
        backend, source = "dshow", "audio=" + device
    else:
        raise ValueError("Recording requires macOS, Linux or Windows (specify --device on Windows)")
    command = ["ffmpeg", "-nostdin", "-loglevel", "error", "-f", backend, "-i", source,
               "-t", str(seconds), "-ar", str(RATE), "-ac", "1", "-f", "s16le", "pipe:1"]
    try:
        take = subprocess.run(command, capture_output=True, timeout=seconds+15)
    except FileNotFoundError as exc:
        raise ValueError("Microphone recording requires ffmpeg") from exc
    except subprocess.TimeoutExpired as exc:
        raise ValueError("Recording timed out. Check the input device and microphone access") from exc
    if take.returncode or len(take.stdout) < 2*round(seconds*RATE)-2:
        detail = take.stderr.decode(errors="replace").strip()
        raise ValueError(f"Recording failed or ended early: {detail}")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as target, wave.open(target, "wb") as wav:
        wav.setparams((1, 2, RATE, 0, "NONE", ""))
        wav.writeframes(take.stdout[:2*round(seconds*RATE)])
    return analyze_sample(path)
