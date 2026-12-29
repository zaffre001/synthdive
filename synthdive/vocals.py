"""Sampled vocal cuts and layered choir, plus independent formant synths."""
import math

import numpy as np

from .audio import RATE, Memo
from .instruments import envelope
from .multisample import SampleLibrary

BANK = SampleLibrary("vocal", {"vocal_chop": ("da", "eh", "air", "ah"), "choir": ("mixed",)}, {},
                     {"vocal_chop": .028, "choir": .48})

# MIDI ranges. Attack and release are in seconds.
RANGES = {"synth_vocal_chop": (36, 96), "synth_choir": (36, 84)}
ATTACK = {"synth_vocal_chop": .004, "synth_choir": .115}
RELEASE = {"synth_vocal_chop": .028, "synth_choir": .48}
SUNG = Memo(64 << 20)

# Resonance centres in Hz and relative amplitudes, from open to rounded vowels.
VOWELS = {
    "ah": ((820, 1320, 2820, 3650, 4750), (1, .67, .29, .15, .065)),
    "eh": ((575, 1900, 2650, 3560, 4600), (1, .53, .30, .14, .058)),
    "ee": ((315, 2350, 3050, 3710, 4650), (1, .34, .24, .12, .05)),
    "oh": ((525, 915, 2630, 3500, 4450), (1, .48, .13, .075, .031)),
    "oo": ((345, 780, 2410, 3370, 4440), (1, .24, .072, .04, .018)),
}
# Time in seconds, compressed to fit short gates. Hold the final vowel through note-off.
SYLLABLES = {
    "ya": ((0, "ee"), (.018, "ee"), (.078, "ah")),
    "hey": ((0, "eh"), (.075, "eh"), (.19, "ee")),
    "woah": ((0, "oo"), (.085, "ah"), (.21, "oh")),
}
ARTICULATIONS = {"synth_vocal_chop": (*VOWELS, *SYLLABLES), "synth_choir": tuple(VOWELS)}


def validate(event):
    from .engine import fields, hz, number
    fields(event, "voice at duration pitch end_pitch articulation formant_shift breath velocity gain pan attack release")
    voice = event["voice"]
    if event.get("articulation", "ah") not in ARTICULATIONS[voice]:
        raise ValueError(f"{voice} articulation must be one of {ARTICULATIONS[voice]}")
    if "pitch" not in event:
        raise ValueError(f"{voice} requires pitch")
    low, high = RANGES[voice]
    for key in ("pitch", "end_pitch"):
        if key in event and not low-.001 <= 69+12*math.log2(hz(event[key])/440) <= high+.001:
            raise ValueError(f"{voice} {key} outside MIDI range {low}–{high}")
    number(event, "formant_shift", -12, 12, 0)
    number(event, "breath", 0, 1, .25)


def _tract(source, style, held, scale, brightness):
    """Filter overlapping frames. Only the syllable onset needs a changing spectrum."""
    size, hop = 2048, 512
    window = np.hanning(size+1)[:-1]
    freq = np.fft.rfftfreq(size, 1/RATE)
    path = SYLLABLES.get(style, ((0, style),))
    times = np.array([t for t, _ in path])*RATE
    if times[-1] > held:
        times *= held/times[-1]
    # Interpolate resonance frequencies, not the waveforms of two sustained vowels.
    centres, levels = np.array([VOWELS[v] for _, v in path]).transpose(1, 2, 0)
    at = np.arange(0, times[-1]+hop, hop)
    shape = .23/(1+(freq/510)**2)
    for f, level, width in zip(centres, levels, (105, 130, 165, 210, 280)):
        centre = np.interp(at, times, f)[:, None]*scale
        peak = np.interp(at, times, level)[:, None]
        shape = shape + peak/(1+((freq-centre)/(width*scale))**2)
    shape *= (1+freq/1100)**brightness
    shape *= freq**2/(freq**2+65**2)

    padded = np.pad(source, size//2)
    frames = np.lib.stride_tricks.sliding_window_view(padded, size)[::hop]
    out = np.zeros_like(padded)
    # Bound the FFT workspace even for a long choir note.
    for start in range(0, len(frames), 64):
        block = np.fft.rfft(frames[start:start+64]*window)
        block *= shape[np.minimum(start+np.arange(len(block)), len(shape)-1)]
        for i, frame in enumerate(np.fft.irfft(block)*window):
            pos = (start+i)*hop
            out[pos:pos+size] += frame
    # Four overlapping Hann windows, applied once on each side of the FFT.
    return out[size//2:-size//2]/1.5


def play(event, pitch, end, held, tail, velocity, attack, seed):
    """Sing the note. Every singer is seeded by the note itself, so a repeat sounds the same."""
    choir = event["voice"] == "synth_choir"
    style = event.get("articulation", "ah")
    key = (choir, style, event.get("formant_shift", 0), event.get("breath", .25),
           pitch, end, held, tail, velocity, attack, seed)
    return SUNG.get(key, lambda: sing(choir, style, event, pitch, end, held, tail, velocity, attack, seed))


def sing(choir, style, event, pitch, end, held, tail, velocity, attack, seed):
    t = np.arange(held+tail)/RATE
    target = pitch*(end/pitch)**np.minimum(t*RATE/held, 1)
    scale = 2**(event.get("formant_shift", 0)/12)
    breath = event.get("breath", .25)
    brightness = (velocity-85)/110 - (.44 if choir else .21)
    sound = np.zeros((len(t), 2))
    # (cents, pan) pairs. Distribute both flat and sharp singers to both sides.
    singers = ((-11, -.82), (8, -.64), (2, -.17), (-2, .17), (11, .82), (-8, .64)) if choir else ((0, 0),)
    for i, (detune, pan) in enumerate(singers):
        # A change of note length must not re-seed the other singers or the drum track.
        rng = np.random.default_rng([seed, round(pitch*100), i, int(choir)])
        throat = scale*(rng.uniform(.86, 1.04) if choir else 1.04)
        vibrato = np.sin(2*np.pi*rng.uniform(4.6, 5.8)*t+rng.uniform(0, 2*np.pi))
        cents = detune + (19 if choir else 14)*vibrato*np.minimum(t/.22, 1)
        cents -= (rng.uniform(15, 48) if choir else 145)*np.exp(-t/(.06 if choir else .018))
        period = RATE/(target*np.exp2(cents/1200))
        # Fractional glottal pulses keep the phase continuous during bends and vibrato.
        cycles = np.cumsum(1/period)+rng.random()
        source = np.maximum(0, 1-np.abs(cycles-np.rint(cycles))*period)*np.sqrt(period)
        source -= 1/np.sqrt(period)
        # Air opens the initial H before the pitch settles. Leave some sibilance
        # above the highest resonance even when singing a dark vowel.
        air = rng.standard_normal(len(t))*breath*(.5+(2.6 if style == "hey" else .8)*np.exp(-t/.034))
        source += air
        tone = _tract(source, style, held, throat, brightness)
        tone += .042*np.convolve(air, np.hanning(9)/4, mode="same")
        angle = (pan+1)*np.pi/4
        sound += tone[:, None]*[math.cos(angle), math.sin(angle)]
    # Keep vowels comparable even when a formant falls between two harmonics.
    sound *= .21/max(.018, sound[:held].std())
    if not choir:
        sound *= (.42+.58*np.exp(-t/.14))[:, None]
    return envelope(sound, held, tail, velocity, attack)
