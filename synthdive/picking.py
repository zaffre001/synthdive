"""Shinyguitar DI plucks, dead strokes and strummed fifths."""
from functools import lru_cache
import json
import math

import numpy as np

from . import whammy
from .audio import RATE, convolve
from .frets import GUITAR, fret_pitch, render_phrase, string_id
from .instruments import BANK_RATE, BANKS, envelope, looped_sample, pluck_dynamics, resample, sample

RANGES = {"picking": (40, 84), "ghost_note": (40, 84), "power_chord": (40, 77)}
ROOTS = (40, *range(42, 85, 3))
ONE_SHOTS = {"ghost_note": round(.16*RATE)}


@lru_cache(maxsize=1)
def catalog():
    return json.loads((BANKS/"picking.json").read_text(encoding="utf8"))


@lru_cache(maxsize=1)
def cabinet():
    """Short speaker response with a low-mid cut and upper-mid pick presence."""
    freq = np.fft.rfftfreq(385, 1/RATE)
    db = np.interp(freq, [0, 68, 145, 360, 500, 800, 1100, 2000, 2800, 4100, 5800, 20000],
                         [-38, -5, -2, -8, -10, -8, -3, 6, 7, 0, -10, -35])
    return np.fft.fftshift(np.fft.irfft(10**(db/20), 385))*np.hanning(385)


def speaker(sound, drive):
    if not drive or len(sound) < len(cabinet()):
        return sound
    amount = min(1., drive/.55)
    wet = np.column_stack([convolve(channel, cabinet(), "same") for channel in sound.T])
    # Taper the edges exposed by the centered filter at note boundaries.
    wet[:16] *= np.linspace(0, 1, 16)[:, None]
    wet[-48:] *= np.linspace(1, 0, 48)[:, None]
    return sound*(1-amount) + wet*amount


def voicing(event):
    """Resolve the sounding keys, or the string of a dead stroke (None for a rake)."""
    from .engine import fields, hz, number
    style = event["articulation"]
    chord = style == "power_chord"
    common = "voice articulation at duration gain pan drive velocity release attack pitch string fret"
    if style == "picking":
        common += " whammy"
    if style == "picking" and "string" in event:
        common += " moves vibrato_cents vibrato_hz vibrato_delay_ms"
    fields(event, common + (" direction strum_ms include_octave" if chord else ""))
    if chord:
        if event.get("direction", "down") not in ("down", "up"):
            raise ValueError("power_chord direction must be down or up")
        if type(event.get("include_octave", True)) is not bool:
            raise ValueError("include_octave must be a boolean")
        if "strum_ms" in event:
            number(event, "strum_ms", 0, 80)

    string = event.get("string")
    if "string" in event or "fret" in event:
        string_id(event)
        key = fret_pitch(event, event.get("fret"))
    elif "pitch" in event:
        key = 69+12*math.log2(hz(event["pitch"])/440)
    elif style == "ghost_note":
        return (None,)
    else:
        raise ValueError(f"{style} requires pitch or string and fret")

    low, high = RANGES[style]
    if chord and event.get("include_octave", True):
        high = 72
    if not low-.001 <= key <= high+.001:
        raise ValueError(f"{style} root outside MIDI range {low}–{high}")
    if style == "ghost_note":
        # A written pitch selects a string, never retunes a percussive hit.
        return (string or next(i for i, base in enumerate(GUITAR, 1) if key >= base-.001),)
    if not chord:
        return (key,)
    keys = (key, key+7, key+12) if event.get("include_octave", True) else (key, key+7)
    if string is not None:
        # The G to B interval changes the usual two-fret reach to three.
        if string < len(keys) or any(k-GUITAR[string-1-i] > 20 for i, k in enumerate(keys)):
            raise ValueError("power_chord needs adjacent strings within 20 frets")
    return keys


def ghost_zone(string, velocity):
    if string is not None:
        return string
    return "soft" if velocity <= 64 else "medium" if velocity <= 96 else "hard"


def _local_rms(x, floor):
    """Interpolate 18 ms levels without following individual string cycles."""
    width = round(.018*RATE)
    power = np.pad(x*x, (0, -len(x) % width)).reshape(-1, width).mean(axis=1)
    return np.sqrt(np.interp(np.arange(len(x))/width-.5, np.arange(len(power)), power) + floor**2)


@lru_cache(maxsize=24)
def _pickup_bands(name):
    """Separate the upper partials and the sound between them in a real pluck."""
    meta = catalog()[name]
    hz = 440*2**((meta["midi"]+meta["cents"]/100-69)/12)
    source = sample("picking", name)/32768.
    spectrum = np.fft.rfft(source)
    freq = np.fft.rfftfreq(len(source), 1/BANK_RATE)
    ratio = freq/hz
    upper = np.interp(ratio, [1.5, 1.88, 4, 7, 11], [0, .67, 1, .52, 0])
    between = np.interp(abs(ratio-np.rint(ratio)), [.06, .21], [0, 1])
    between *= np.interp(freq, [0, 120, 320, 460, 900, 2080, 5200], [0, 0, 1, .8, .42, .35, 0])
    return hz, np.fft.irfft(spectrum*upper, len(source)), np.fft.irfft(spectrum*between, len(source))


def _pickup_texture(sound, event, midi, velocity, rr, used):
    """Keep one sounding string. Only pitched partials follow its motion."""
    pitches = [midi, midi+event.get("bend_semitones", 0)]
    pitches.extend(fret_pitch(event, move["fret"]) for move in event.get("moves", []))
    root = min(ROOTS, key=lambda k: abs(k-max(pitches)))
    pluck = f"{root}_vl{1+(velocity-1)//32}_rr{rr}"
    brush = f"ghost_{min(6, event['string']+1)}_rr{rr}"
    if used is not None:
        used.update((pluck, brush))
    hz, upper, friction = _pickup_bands(pluck)
    # Use the take once, fading back to the original pickup before its end.
    bed = sound[:round(len(upper)*RATE/BANK_RATE)]
    x = bed.mean(axis=1)
    t = np.arange(len(x))/RATE
    amount = event["pickup_texture"]*np.minimum(1, (t[-1]-t)/.04)
    level = _local_rms(x, 0)
    if max(pitches)-min(pitches) <= 8:
        # Track the SG fundamental through slides and bends. Wider runs can
        # put the second harmonic inside this band, so keep only the contact.
        center = 440*2**(((min(pitches)+max(pitches))/2-69)/12)
        n = 1 << (len(x)+RATE//16-1).bit_length()
        band = np.interp(np.fft.fftfreq(n, 1/RATE)/center, [.55, .78, 1.22, 1.53], [0, 1, 1, 0])
        fundamental = np.fft.ifft(2*np.fft.fft(x, n)*band)[:len(x)]
        cycles = np.unwrap(np.angle(fundamental))/(2*np.pi)
        pos = BANK_RATE*((cycles-cycles[0])/hz+.008)
        partials = np.interp(pos, np.arange(len(upper)), upper, left=0, right=0)
        partials /= _local_rms(partials, .003)
        mix = amount*np.minimum(1, t/.019)*np.clip((len(upper)-pos)/(.25*BANK_RATE), 0, 1)
        bed -= (.37*mix*(x-fundamental.real))[:, None]
        bed *= (1-.17*mix)[:, None]
        bloom = .32+.86*np.minimum(1, t/.36)
        bed += (.104*level*mix*bloom*partials)[:, None]

    # The muted adjacent string and the pick scrape stay in real time.
    scrape = np.interp(t*BANK_RATE, np.arange(len(friction)), friction)
    scrape /= _local_rms(scrape, .000035)
    scrape *= np.minimum(1, t/.005)*np.minimum(1, (t[-1]-t)/.30)
    noise = sample("picking", brush)/32768.
    touch = np.interp(t*BANK_RATE*.89, np.arange(len(noise)), noise, right=0)
    touch *= np.minimum(1, t/.001)/max(.01, noise.std())
    bed += (amount*level*(.20*scrape+.32*touch))[:, None]


def add_contact(sound, event, held, velocity, take, used):
    """Blend the first studio solo's pick and finger lift into a fretted SG take."""
    midi = fret_pitch(event, event["fret"]) - min(0, event.get("bend_semitones", 0))
    root = min(ROOTS, key=lambda k: abs(k-midi))
    rr = take % 4 + 1

    def layer(name, start, step, decay, gain):
        # Stay inside the release allotted by the next note on this string.
        frames = min(round(.135*RATE), len(sound)-start)
        if frames < 2:
            return
        clip = resample(sample("picking", name)[:, None], step, frames)[:, 0]
        if used is not None:
            used.add(name)
        t = np.arange(len(clip))/RATE
        clip *= np.exp(-t/decay)*np.minimum(1, t*3000)
        if start == 0:
            # Only the attack needs the bright pickup. Keep the body of the
            # fretted recording, including any slide or rise of a bend.
            n = 1 << (2*len(clip)-1).bit_length()
            db = np.interp(np.fft.rfftfreq(n, 1/RATE), [0,420,900,2100,6800,12000],
                           [-50,-24,-10,0,0,-10])
            clip = np.fft.irfft(np.fft.rfft(clip, n)*10**(db/20), n)[:len(clip)]
        fade = min(round(.004*RATE), len(clip)//2)
        clip[-fade:] *= np.linspace(1, 0, fade)
        sound[start:start+len(clip)] += clip[:, None]*(gain*event["pick_contact"])

    if event.get("pick_contact"):
        step = BANK_RATE/RATE*2**((midi-root)/12)
        layer(f"{root}_vl{1+(velocity-1)//32}_rr{rr}", 0, step, .029, .38*(velocity/100)**1.9)
        layer(f"{root}_release_rr{rr}", held, BANK_RATE/RATE, .038, .21)
    if event.get("pickup_texture") and held > 1:
        _pickup_texture(sound[:held], event, midi, velocity, rr, used)


def strokes(event, keys, velocity):
    """Sample root, zone, key and velocity of each string in the order they are struck."""
    if event.get("direction") == "up":
        keys = keys[::-1]
    result = []
    for i, key in enumerate(keys):
        # Faster strokes under a harder pick.
        level = max(1, velocity-5*i)
        root = min(ROOTS, key=lambda k: abs(k-key))
        result.append((root, f"{root}_vl{1+(level-1)//32}", key, level))
    return result


def reserve(event, keys, velocity, takes):
    """Recordings for this event. Taken in score order, so that notes can be sounded in any order."""
    if event["articulation"] == "ghost_note":
        zones, count = [f"ghost_{ghost_zone(keys[0], velocity)}"], 5
    else:
        zones, count = [zone for _, zone, _, _ in strokes(event, keys, velocity)], 4
    names = []
    for zone in zones:
        # Keep each sample zone's alternation independent, including chord voices.
        take = takes.get(zone, 0)
        takes[zone] = take+1
        names.append((zone, 1+take % count))
    return names


def play(event, keys, velocity, held, tail, attack, chosen, used, unit=1, transitions=None):
    def read(name):
        if used is not None:
            used.add(name)
        return sample("picking", name)

    def pick(stroke, take, length):
        root, _, key, level = stroke
        zone, rr = take
        name = f"{zone}_rr{rr}"
        meta = catalog()[name]
        source = read(name)
        step = BANK_RATE/RATE*2**((key-root-meta["cents"]/100)/12)
        def initial(frames, positions=None):
            return looped_sample(source, meta["loop_start"], step, frames, decay=1.45,
                                 decay_start=len(source)/(step*RATE), positions=positions)

        if event.get("moves", []) != [] or event.get("vibrato_cents"):
            # One pick for the whole run, without damper noise at each move.
            return render_phrase(event, unit, held, tail, level, attack, transitions, initial)
        if "whammy" in event:
            sound = whammy.play(event, unit, source, meta["loop_start"], step, length+tail,
                                decay=1.45, decay_start=len(source)/(step*RATE))
        else:
            sound = initial(length+tail)
        damper = None
        if tail:
            release = read(f"{root}_release_rr{rr}")
            damper = resample(release[:, None], BANK_RATE/RATE, tail)
            damper *= math.exp(-length/(1.4*RATE))
        return envelope(sound, length, tail, level, attack, damper)

    if event["articulation"] == "ghost_note":
        zone, rr = chosen[0]
        source = read(f"{zone}_rr{rr}")
        sound = resample(source[:, None], BANK_RATE/RATE, held+tail)
        sound = pluck_dynamics(sound, velocity, False, False)
        return envelope(sound, held, tail, velocity, attack)
    struck = strokes(event, keys, velocity)
    if len(keys) == 1:
        return pick(struck[0], chosen[0], held)

    # All strings are lifted together.
    gap = (10-5*velocity/127)*(len(keys)-1)
    spread = round(event.get("strum_ms", gap)*RATE/1000)
    if "strum_ms" not in event:
        spread = min(spread, held//2)
    if spread >= held-1:
        raise ValueError("strum_ms must fit inside duration")
    sound = np.zeros((held+tail, 1))
    for i, (stroke, take) in enumerate(zip(struck, chosen)):
        start = round(spread*i/(len(keys)-1))
        sound[start:] += pick(stroke, take, held-start)
    # Sum the pickup signal before the engine's single amp/speaker stage.
    return sound/math.sqrt(len(keys))
