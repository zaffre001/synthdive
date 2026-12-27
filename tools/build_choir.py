"""Build stereo sections from the VocalSet sustained vowels (see CREDITS.txt).

Run with the directory of <singer>_long_{straight,forte,messa}_<vowel>.wav files. Only the
bank builder uses these files. The renderer reads the premixed 32 kHz sections.
"""
from functools import lru_cache
import json
from pathlib import Path
import sys
import wave

import numpy as np

SOURCE_RATE = 44100
RATE = 32000
GATE = round(2.53*RATE)
TAIL = round(.55*RATE)
FRAMES = GATE+TAIL
DEST = Path(__file__).resolve().parents[1]/"synthdive"/"banks"

# These are ensemble seats, not claims about individual singers' voice types.
# The alto line includes two mezzos, a countertenor and low soprano takes.
SECTIONS = {
    "bass": ((38, 42, 47, 52, 57), ("m4", "m8", "m10", "m1", "m3", "m6")),
    "tenor": ((48, 53, 58, 63, 69), ("m2", "m3", "m7", "m11", "m5", "m8")),
    "alto": ((53, 58, 63, 68, 74), ("f5", "f8", "m9", "f4", "f6", "f9")),
    "soprano": ((60, 65, 70, 75, 81), ("f1", "f2", "f3", "f7", "f5", "f4")),
}


def hz(midi):
    return 440*2**((midi-69)/12)


def lowest(singer):
    return 60 if singer.startswith("f") or singer == "m9" else 48


def source_note(singer, key):
    # Use the closest clean register. Some third tones are missing or unstable.
    low = lowest(singer)
    if singer == "m7":
        return 60
    notes = (low, low+12) if singer in ("m2", "m9") else (low, low+12, low+17)
    return min(notes, key=lambda note: abs(note-key))


@lru_cache(None)
def recording(directory, singer, vowel, note, style):
    path = directory/f"{singer}_long_{style}_{vowel}.wav"
    with wave.open(str(path)) as stream:
        if stream.getparams()[:3] != (1, 2, SOURCE_RATE):
            raise ValueError(f"Expected mono PCM16 at {SOURCE_RATE} Hz in {path}")
        x = np.frombuffer(stream.readframes(stream.getnframes()), "<i2").astype(float)
    x -= x.mean()

    # Measure the local period near the known note every 10 ms. Normalize
    # correlations for unequal overlap and refine the peak between samples.
    hop = SOURCE_RATE//100
    frames = np.lib.stride_tricks.sliding_window_view(x, 4*hop)[::hop]
    period = SOURCE_RATE/hz(note)
    lo, hi = round(period*.90), round(period*1.10)
    ac = np.fft.irfft(abs(np.fft.rfft(frames, n=4096))**2)
    ac = ac[:, :hi+2]/(4*hop-np.arange(hi+2))
    level = np.sqrt(np.maximum(ac[:, 0], 1))
    idx = ac[:, lo:hi+1].argmax(axis=1)+lo
    a, b, c = (ac[np.arange(len(idx)), idx+i] for i in (-1, 0, 1))
    periods = idx+np.clip((c-a)/np.maximum(1e-6, 2*(2*b-a-c)), -.5, .5)
    valid = ((b > .65*level**2) & (level > .01*level.max())
             & (abs(np.log2(periods/period)) < .11))
    # The next register is an octave up. It also correlates at this lag,
    # but it already repeats after just half (or a third) of a cycle.
    if note == lowest(singer):
        for divisor in (2, 3):
            short = np.rint(periods/divisor).astype(int)
            valid &= ac[np.arange(len(short)), short] < .93*b
    # Bridge single bad measurements but never join two different notes.
    good = np.flatnonzero(valid)
    runs = np.split(good, np.flatnonzero(np.diff(good) > 6)+1)
    run = max(runs, key=len)
    if len(run) < 85:
        raise ValueError(f"No stable {note} in {path}")
    run = run[level[run] > .22*np.median(level[run])]
    times = (run+2)*hop
    stable = (times > times[0]+.2*SOURCE_RATE) & (times < times[-1]-.18*SOURCE_RATE)
    pitch = SOURCE_RATE/np.median(periods[run][stable])
    return x, int(times[0]), int(times[-1]), pitch, np.median(level[run][stable]), path.name


def style_for(singer, note, vowel, rr):
    # Use a second real performance when available. Keep the isolated straight
    # tone where a register in the other takes is missing or unstable.
    if singer not in ("m8", "m3", "m11", "m4", "f4", "f3", "f8", "f5"):
        return "straight"
    first_loud = singer in ("m3", "f4", "f8")
    style = "forte" if first_loud != bool(rr) else "messa"
    if (singer == "m4" and note == 48 and vowel == "a" or
            singer == "f3" and note == 72 or
            singer == "m11" and (note == 65 or note == 48 and style == "messa")):
        return "straight"
    return style


def transpose(source, pitch, step):
    """A single playback rate preserves the recorded vibrato and dynamics."""
    # Apply a fixed EQ for the entire take. Estimate the singer's resonances
    # from harmonic powers and partially compensate for transposition.
    f = np.fft.rfftfreq(len(source), 1/SOURCE_RATE)
    spectrum = np.fft.rfft(source)
    harmonics = np.arange(1, round(12000/pitch))*pitch
    power = np.bincount(np.rint(f/pitch).astype(int), weights=abs(spectrum)**2)
    log_mag = .5*np.log(power[1:len(harmonics)+1]+1)
    env = np.convolve(np.pad(log_mag, 1, mode="edge"), [.15, .7, .15], "valid")
    ratio = step*RATE/SOURCE_RATE
    diff = np.interp(f*ratio, harmonics, env)-np.interp(f, harmonics, env)
    band = np.clip((f-38)/45, 0, 1)*np.clip((SOURCE_RATE/(2*step)-f)/1500, 0, 1)
    signal = np.fft.irfft(spectrum*band*np.exp(np.clip(diff*.81, -1.4, 1.7)), len(source))
    y = np.interp(np.arange(0, len(signal)-1, step), np.arange(len(signal)), signal)
    return y/y.std()


def singer_layer(take, note, key, detune, delay, release):
    x, start, end, pitch, level, filename = take
    step = SOURCE_RATE/RATE*hz(key)/pitch*2**(detune/1200)
    # Keep the attack and release when there is air between the registers.
    # Connected notes need a fade inside the vowel to exclude adjacent pitches.
    pre = round(.09*SOURCE_RATE)
    gap = x[max(0, start-pre):max(0, start-pre//2)]
    onset = bool(len(gap) and gap.std() < level*.14)
    post = x[end+round(.055*SOURCE_RATE):end+round(.125*SOURCE_RATE)]
    ending = bool(len(post) and post.std() < level*.15)
    a = max(0, start-round(.05*step*RATE)) if onset else start
    b = min(len(x), end+round(.098*SOURCE_RATE)) if ending else end-round(.09*SOURCE_RATE)
    voice = transpose(x[a:b], pitch, step)
    lead = round((delay+(0 if onset else .044))*RATE)
    attack = round((.027 if onset else .075)*RATE)
    voice[:attack] *= np.sin(np.linspace(0, np.pi/2, attack))**2
    fall = round((.054 if ending else .168)*RATE)
    voice[-fall:] *= np.cos(np.linspace(0, np.pi/2, fall))**2

    # Extend the interior separately for each singer, then store the real
    # ending at the gate for the sampler's key-off crossfade.
    out = np.zeros(FRAMES)
    useful = len(voice)-round((.19 if ending else .26)*RATE)
    if useful < round(.44*RATE):
        raise ValueError(f"Short sustain in {filename} at MIDI {note}")
    pos = min(useful, GATE-lead)
    out[lead:lead+pos] = voice[:pos]
    first = round(.26*useful)
    overlap = round(.29*useful)
    phase = np.linspace(0, np.pi/2, overlap)
    while pos < GATE-lead:
        idx = lead+pos-overlap
        count = min(useful-first, GATE-idx)
        out[idx:idx+overlap] *= np.cos(phase)
        fill = voice[first:first+count].copy()
        fill[:overlap] *= np.sin(phase)
        out[idx:idx+count] += fill
        pos += count-overlap
    n = min(TAIL, round(release*RATE+(.095*SOURCE_RATE/step if ending else 0)))
    out[GATE:GATE+n] = voice[-n:]
    out[GATE:GATE+n] *= np.cos(np.linspace(0, np.pi/2, n))
    return out, dict(file=filename, note=note, start=a, end=b, rate=round(float(step), 6),
                     onset=onset, ending=ending)


def section(directory, singers, vowel, key, rng, rr):
    out = np.zeros((FRAMES, 2))
    sources = []
    pans = rng.permutation(np.linspace(-.9, .9, len(singers)))
    cents = rng.permutation(np.linspace(-7, 7, len(singers)))
    delays = rng.permutation(np.linspace(0, .052, len(singers)))
    for singer, offset, pan, delay in zip(singers, cents, pans, delays):
        if singer == "m7" and key < 54:
            singer = "m6"
        note = source_note(singer, key)
        style = style_for(singer, note, vowel, rr)
        take = recording(directory, singer, vowel, note, style)
        y, meta = singer_layer(take, note, key, offset, delay, rng.uniform(.10, .215))
        gain = rng.uniform(.67, 1.16)*(.83 if style == "straight" else 1.26)
        out += y[:, None]*np.sqrt([1-pan, 1+pan])*gain
        sources.append(meta)
    return out*(.082/out[:GATE].std()), sources


def breaths(directory, samples, catalog):
    # Short inhales between isolated tones. Trigger only at phrase breaks.
    for i, (name, start, end) in enumerate([("f4_long_straight_u.wav", 3.3, 3.9),
                                             ("m3_long_straight_o.wav", 3.87, 4.5)]):
        a, b = round(start*SOURCE_RATE), round(end*SOURCE_RATE)
        with wave.open(str(directory/name)) as stream:
            stream.setpos(a)
            src = np.frombuffer(stream.readframes(b-a), "<i2").astype(float)
        y = np.interp(np.arange(0, len(src)-1, SOURCE_RATE/RATE), np.arange(len(src)), src)
        # Remove low room rumble, and taper both sides of the isolated breath.
        y -= np.convolve(y, np.hanning(141)/70, "same")
        y *= np.hanning(len(y))
        key = f"choir_breath_{i}"
        samples[key] = np.rint(np.column_stack((y, y))*(.35*32767/abs(y).max())).astype("<i2")
        catalog[key] = dict(voice="choir_breath", articulation="inhale", bank="choir", dynamic=1,
                            frames=len(y), sources=[dict(file=name, start=a, end=b)])


def build(directory):
    rng = np.random.default_rng(35105)
    catalog = {}
    samples = {}
    for part, (keys, singers) in SECTIONS.items():
        voice = "choir_"+part
        for key in keys:
            for rr in range(2):
                vowels = {v: section(directory, singers, v, key, rng, rr) for v in ("a", "o", "u")}
                # Round the lips for the initial glide, then open fully to /a/.
                a, o, u = (vowels[v][0] for v in "aou")
                phase = np.clip((np.arange(FRAMES)/RATE-.115)/.13, 0, 1)[:, None]*np.pi/2
                wa = .93*u*np.cos(phase)+a*np.sin(phase)+.38*o*np.sin(2*phase)
                vowels["wa"] = wa, [s for v in "uoa" for s in vowels[v][1]]
                for vowel, (audio, sources) in vowels.items():
                    name = f"{voice}_{vowel}_{key}_{rr}"
                    samples[name] = np.rint(audio*32767).astype("<i2")
                    if np.max(abs(audio)) >= 1:
                        raise ValueError(f"Clipping {name}")
                    catalog[name] = dict(voice=voice, articulation=vowel, bank="choir", midi=key,
                                         dynamic=1, frames=FRAMES, gate=GATE, loop=True, key_off=True, sources=sources)
        print(voice, flush=True)
    breaths(directory, samples, catalog)
    np.savez_compressed(DEST/"choir.npz", **samples)
    (DEST/"choir.json").write_text(json.dumps(catalog, indent=2)+"\n", encoding="utf8")


if __name__ == "__main__":
    build(Path(sys.argv[1]))
