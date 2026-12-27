"""Original Pick Band studio channels, bus processing and first solo take."""
import wave

import numpy as np

from synthdive import electric, preset
from synthdive.audio import RATE
from synthdive.engine import mix_project
from synthdive.frets import fret_pitch
from synthdive.instruments import (BANK_RATE, add_room, envelope, looped_sample, pluck_dynamics,
                                   resample, sample)
from synthdive.picking import ROOTS

TRACKS = ("Guitar_L", "Guitar_R", "Bass", "Kick", "Snare", "Toms", "Cymbals")


def track(event):
    part = event["part"]
    if part == "guitars":
        return "Guitar_L" if event["pan"] < 0 else "Guitar_R"
    if part == "kit":
        if "snare" in event["piece"]:
            return "Snare"
        if "tom" in event["piece"]:
            return "Toms"
        return "Cymbals"
    return part.title()


def solo(score, name):
    events = []
    for e in score["events"]:
        if track(e) == name:
            events.append(e)
        elif name.startswith("Guitar") and e["part"] == "guitars":
            # Keep both take counters advancing exactly as in the full score.
            events.append(dict(e, gain=0))
    if not events:
        frames = round(RATE * score["length"] * 60 / score["bpm"])
        return np.zeros((frames, 2))
    return mix_project(dict(score, events=events, room=0))


def eq(x, points):
    """Apply the EQ to the entire cycle, including the crossover back to bar one."""
    f = np.fft.rfftfreq(len(x), 1/RATE)
    db = np.interp(f, *zip(*points))
    spectrum = np.fft.rfft(x, axis=0)*10**(db[:, None]/20)
    return np.fft.irfft(spectrum, n=len(x), axis=0)


def room(x, amount):
    add_room(x, amount, True, .85)
    return x


def channel(name, x):
    if name.startswith("Guitar"):
        x = eq(x, [(0,-15), (90,-1), (175,.7), (262,.3), (440,-1), (830,1.4),
                   (1500,.2), (2200,-2.1), (3400,1.2), (5100,3.2), (8800,0)])
        return room(.638*np.tanh(1.74*x), .11)
    if name == "Bass":
        x = eq(x, [(0,-45), (23,-12), (39,3.9), (48,3.8), (62,-1), (71,-2), (85,1),
                   (116,.3), (184,-2.2), (310,-1.9), (480,0), (850,3), (1420,4),
                   (3000,2.5), (6000,-5), (13000,-30)])
        return .33*np.tanh(3.5*x)
    if name == "Kick":
        x = eq(x, [(0,-50), (30,-25), (53,1.8), (66,1.5), (114,-4), (230,-4),
                   (560,-2), (1000,2), (2350,10), (4100,14), (7000,8), (13000,0)])
        return room(x, .044)
    if name == "Snare":
        x = eq(x, [(0,-40), (80,-10), (160,.5), (215,1.2), (380,-2), (610,-1.5),
                   (1200,0), (2200,2), (5400,3.2), (8800,1.5), (14500,0)])
        return room(.52*np.tanh(2.35*x), .215)
    if name == "Toms":
        x = eq(x, [(0,-40), (62,-6), (105,1.5), (300,-2.7), (760,-2),
                   (2000,2), (4400,5), (11000,1)])
        return room(1.08*x, .17)
    x = eq(x, [(0,-44), (400,-10), (870,-3), (1600,-.5), (2900,-1.5),
               (5100,0), (8900,1.8), (14000,1)])
    return room(1.07*x, .16)


def smooth(db, attack, release):
    # Two passes let both ends see the previous/next cycle.
    for _ in range(2):
        for i in range(len(db)-1, -1, -1):
            db[i] = max(db[i], db[(i+1) % len(db)]-attack)
        for i in range(len(db)):
            db[i] = max(db[i], db[i-1]-release)
    return db


def master_gain(x):
    block = RATE//1000
    chunks = np.pad(x, ((0, -len(x) % block), (0, 0)), mode="wrap").reshape(-1, block, 2)
    power = (chunks**2).mean(axis=(1, 2))
    kernel = np.hanning(67)
    rms = np.sqrt(np.convolve(np.pad(power, (33, 33), mode="wrap"), kernel/kernel.sum(), "valid"))
    compression = smooth(np.maximum(0, 20*np.log10((rms+1e-5)/.20))*.33, .13, .014)
    peaks = np.abs(chunks).max(axis=(1, 2))
    limiting = smooth(np.maximum(0, 20*np.log10((peaks+1e-5)/.82)-compression), 1.4, .115)
    t = np.arange(len(x))/block-.5
    reduction = np.interp(t, np.arange(len(compression)), compression+limiting, period=len(compression))
    gain = 10**(-reduction[:, None]/20)
    return gain * 10**(-1.15/20) / np.abs(x*gain).max()


def print24(path, pcm):
    if np.abs(pcm).max() >= 2**23:
        raise ValueError(f"Overload on {path}")
    raw = pcm.astype("<i4").view("u1").reshape(-1, 4)[:, :3].tobytes()
    with wave.open(str(path), "wb") as f:
        f.setparams((2, 3, RATE, 0, "NONE", ""))
        f.writeframes(raw)


def mono_eq(x, curve):
    return eq(x[:, None], curve)[:, 0]


def first_bends(notes, beat, release):
    """The first solo resampled an already tuned DI for vibrato, before the amp."""
    takes = {}
    for e in notes:
        if e.get("articulation") != "bend" or not e.get("vibrato_cents"):
            continue
        key = fret_pitch(dict(e, voice="electric_guitar"), e["fret"])
        group = ("bend", key, e["bend_semitones"], e["string"])
        take = takes.get(group, 0)
        name, meta = electric.select_take(*group, take)
        takes[group] = take+1
        start, held = round(e["at"]*beat), round(e["duration"]*beat)
        following = (round(n["at"]*beat) for n in notes
                     if n.get("string") == e["string"] and n["at"] > e["at"])
        tail = round(release*RATE)
        tail = min(tail, min(following, default=start+held+tail)-start-held)
        source = sample("electric_techniques", name)
        step = BANK_RATE/RATE * 2**((key-meta["midi"])/12)
        sound = looped_sample(source, meta["loop_start"], step, held+tail, decay=.96,
                              decay_start=len(source)/(step*RATE))
        pos = electric.bend_motion(held, tail, e["vibrato_cents"], step*RATE/BANK_RATE,
                                  e["bend_semitones"], None)
        if pos is not None:
            sound[:, 0] = np.interp(pos, np.arange(len(sound)), sound[:, 0])
        sound = pluck_dynamics(sound, e["velocity"], False, False)
        yield start, envelope(sound, held, tail, e["velocity"], .0004)[:, 0]*np.cos(np.pi/4)


def lead_di(score):
    """SG performance with extra pick contact and finger lift from Shinyguitar."""
    notes = [dict(e) for e in score["events"] if e["part"] == "lead"]
    # Use one pickup throughout. On short notes use the SG's body, too.
    for e in notes:
        if e.get("articulation") == "picking":
            del e["articulation"]
        if e.get("articulation") == "bend" and e.get("vibrato_cents"):
            e["gain"] = 0  # Keep the original string occupancy for releases.
    layer = dict(voice="electric_guitar", release=.085)
    dry = dict(score, room=0, events=notes, parts={"lead": dict(layers=[layer])})
    x = mix_project(dry)[:, 0]
    contact, lift = np.zeros_like(x), np.zeros_like(x)
    beat = RATE*60/score["bpm"]
    for at, bend in first_bends(notes, beat, layer["release"]):
        x[at:at+len(bend)] += bend

    def place(dest, at, clip, decay, level=1):
        t = np.arange(len(clip))/RATE
        env = level*np.exp(-t/decay)*np.minimum(1, t*3000)
        dest[(at+np.arange(len(clip))) % len(x)] += clip[:, 0]*env

    for i, event in enumerate(notes):
        if "string" not in event or event.get("articulation") == "ghost_note":
            continue
        at = round(event["at"]*beat)
        midi = fret_pitch(dict(event, voice="electric_guitar"), event["fret"])
        midi -= min(0, event.get("bend_semitones", 0))
        key = min(ROOTS, key=lambda root: abs(root-midi))
        velocity = event.get("velocity", 90)
        take = 1+i%4
        name = f"{key}_vl{1+(velocity-1)//32}_rr{take}"
        step = BANK_RATE/RATE*2**((midi-key)/12)
        pluck = resample(sample("picking", name)[:, None], step, int(.135*RATE))
        place(contact, at, pluck, .029, (velocity/100)**1.9)
        release = sample("picking", f"{key}_release_rr{take}")
        noise = resample(release[:, None], BANK_RATE/RATE, len(pluck))
        place(lift, at+round(event["duration"]*beat), noise, .038)
    contact = mono_eq(contact, [(0,-50), (420,-24), (900,-10), (2100,0), (6800,0), (12000,-10)])
    return x + .38*contact + .31*lift


def amp(x, drive=23):
    x = mono_eq(x, [(0,-70), (100,-24), (210,-9), (350,-1), (700,0), (1090,2),
                    (1800,5), (3000,8), (6800,10), (10500,4), (15000,-20)])
    # Three-times oversampling around the two nonlinear stages.
    y = np.empty(3*len(x))
    y[::3] = x
    y[1::3] = (2*x + np.roll(x, -1))/3
    y[2::3] = (x + 2*np.roll(x, -1))/3
    v = np.tanh(drive*y+.19)-np.tanh(.19)
    v = np.tanh(1.85*v+.33*v*v)
    kernel = np.hanning(7)
    x = np.convolve(np.pad(v, (3,3), mode="wrap"), kernel/kernel.sum(), "valid")[::3]
    return mono_eq(x, [(0,-80), (120,-25), (200,-6), (350,0), (590,0), (760,-1),
                       (920,-2.5), (1300,.6), (1750,-1.8), (2170,1.8), (2640,-2.2),
                       (3200,2), (4030,-1.3), (4650,-4), (7800,-25), (10000,-40), (24000,-80)])


def lead_fx(x, tempo):
    stereo = np.column_stack([x, x])
    echo = mono_eq(x, [(0,-55), (170,-12), (440,0), (1240,-1), (2600,-3), (4400,-8), (12000,-36)])
    for i in (0, 1):
        stereo[:, i] += np.roll(echo, round(RATE*(.018+.009*i)))*.13
        for repeat in range(3):
            frames = round(RATE*60/tempo*(repeat+.5+.25*i))
            stereo[:, i] += np.roll(echo, frames)*.138*.29**repeat
    add_room(stereo, .185, True, 1.38)
    return stereo


def band_tracks():
    score = preset("pick_band", bpm=112, bars=8, seed=0)
    tracks = [channel(name, solo(score, name)) for name in TRACKS]
    gain = master_gain(sum(tracks)) * (2**23-1)
    return [np.rint(track*gain).astype(np.int64) for track in tracks]


def first_solo(score, backing, folder):
    """Preserve the first performance with its original amp and common mix trim."""
    di = lead_di(score)
    lead = lead_fx(amp(di), score["bpm"])
    lead *= .093*2**23 / max(1e-9, lead.std())
    trim = (2**23-1)*10**(-1.2/20) / np.abs(sum(backing)+lead).max()
    folder.mkdir(parents=True, exist_ok=True)
    master = np.zeros_like(lead, dtype=np.int64)
    for i, (name, samples) in enumerate(zip((*TRACKS, "Lead"), (*backing, lead)), 1):
        pcm = np.rint(samples*trim).astype(np.int64)
        master += pcm
        print24(folder/f"{i:02}_{name}.wav", pcm)
    print24(folder/"first_master.wav", master)
    dry_pcm = np.rint(di*(2**23-1)*.65/max(1e-9, np.abs(di).max())).astype(np.int64)
    print24(folder/"first_DI.wav", np.column_stack([dry_pcm, dry_pcm]))
