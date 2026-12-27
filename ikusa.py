"""ikusa: a 40-bar orchestral battle theme that loops, D Dorian, 160 BPM, 4/4, plus a 2-bar intro.

Timing is in quarter notes. Mode, ostinato and orchestration follow the game-orchestra rules in
the research document; the other battle devices below are common practice, not from it:
- a one-shot intro (a hit, then a chromatic run) and a tight loop of one minute;
- harmonic stasis: the bass holds D under every chord of the theme, and the mode is
  Dorian (the B natural in bars 3, 5 and 7 of the theme);
- a galloping string ostinato, the bass striking the root in eighths, accents in 3+3+2;
- B climbs with the bass (B-flat, C, A7 over C-sharp, D minor) and uses sus4 chords;
- the theme returns a minor third higher (F Dorian) with the full orchestra;
- a chromatic run and drum rolls lead back to the start.
Sections: theme 8, theme with new colours 8, B 8, theme in F 8, return 8.
Melody notes are written once and played on parts (stacks of voices, see the README).
Part effects put the accompanying brass and the timpani further back than the melody.
Orchestration: trumpet has the theme first, then violins with flute and oboe; trombones
and tuba play the syncopated chords; horns hold the chords and double the theme below;
timpani mark the 3+3+2 accents.
Run from the repository root:
    python3 ikusa.py output/ikusa.wav output/ikusa.json output/ikusa_intro.wav output/ikusa_preview.wav
The last file is the intro followed by the loop twice.
"""
import json
import math
import random
import sys
import wave
from pathlib import Path

import numpy as np

from synthdive import render
from synthdive.engine import RATE, mix_project

BPM = 160
INTRO_SECONDS = 8*60/BPM
NAMES = "C C# D D# E F F# G G# A A# B".split()


def midi(name):
    step = "C D EF G A B".index(name[0])
    return 12*(int(name[-1]) + 1) + step + {"#": 1, "b": -1}.get(name[1:-1], 0)


def name(m):
    return NAMES[m % 12] + str(m//12 - 1)


# chord: bass note, three trombone notes
CHORDS = {
    "Dm": ("D2", "A3 D4 F4"), "G/D": ("D2", "G3 B3 D4"), "C/D": ("D2", "G3 C4 E4"),
    "Bb": ("Bb2", "Bb3 D4 F4"), "C": ("C3", "G3 C4 E4"), "A7/C#": ("C#3", "A3 E4 G4"),
    "Dm^": ("D3", "A3 D4 F4"), "C7": ("C3", "Bb3 C4 E4"),
    "Fm": ("F2", "C4 F4 Ab4"), "Bb/F": ("F2", "Bb3 D4 F4"), "Eb/F": ("F2", "Bb3 Eb4 G4"),
    "Db": ("Db3", "Ab3 Db4 F4"), "Eb": ("Eb3", "Bb3 Eb4 G4"), "Fm^": ("F3", "C4 F4 Ab4"),
    "Asus4": ("A2", "A3 D4 E4"), "A7": ("A2", "A3 C#4 G4"),
}
CHORDS = {k: (midi(b), [midi(p) for p in t.split()]) for k, (b, t) in CHORDS.items()}

# Theme: a 3+3+2 head, then a long note. B natural is the Dorian sixth.
THEME = [
    [(0, .75, "D5"), (.75, .75, "F5"), (1.5, .5, "A5"), (2, 1.25, "G5"), (3.5, .5, "F5")],
    [(0, .75, "E5"), (.75, .75, "D5"), (1.5, 2, "A4")],
    [(0, .75, "D5"), (.75, .75, "G5"), (1.5, .5, "B5"), (2, 1.25, "A5"), (3.5, .5, "G5")],
    [(0, .75, "F5"), (.75, .75, "E5"), (1.5, 2.5, "D5")],
    [(0, .75, "A5"), (.75, .75, "G5"), (1.5, .5, "A5"), (2, 1.25, "B5"), (3.5, .5, "A5")],
    [(0, .75, "G5"), (.75, .75, "E5"), (1.5, .5, "C5"), (2, 1.5, "E5"), (3.5, .5, "D5")],
    [(0, .75, "B4"), (.75, .75, "D5"), (1.5, .5, "G5"), (2, 1, "F5"), (3, .5, "E5"), (3.5, .5, "D5")],
    [(0, 2.5, "D5")],
]
THEME_ON = THEME[:7] + [[(0, 1.5, "D5"), (2, .5, "A4"), (2.5, .5, "C5"), (3, .5, "D5"), (3.5, .5, "E5")]]
# B: one figure climbs with the bass, twice, the second time an octave area higher.
CLIMB = [
    [(0, 1.5, "F5"), (1.5, .5, "D5"), (2, .75, "F5"), (2.75, .75, "Bb5"), (3.5, .5, "A5")],
    [(0, 1.5, "G5"), (1.5, .5, "E5"), (2, .75, "G5"), (2.75, .75, "C6"), (3.5, .5, "Bb5")],
    [(0, 1, "A5"), (1, .5, "G5"), (1.5, .5, "E5"), (2, 1, "C#5"), (3, .5, "E5"), (3.5, .5, "G5")],
    [(0, 2, "F5"), (2, .5, "E5"), (2.5, .5, "D5"), (3, 1, "A4")],
    [(0, 1.5, "D5"), (1.5, .5, "F5"), (2, .75, "Bb5"), (2.75, .75, "D6"), (3.5, .5, "C6")],
    [(0, 1.5, "C6"), (1.5, .5, "G5"), (2, .75, "C6"), (2.75, .75, "E6"), (3.5, .5, "D6")],
    [(0, 1, "C#6"), (1, .5, "A5"), (1.5, .5, "G5"), (2, 1, "E5"), (3, .5, "G5"), (3.5, .5, "A5")],
    [(0, 1.5, "A5"), (1.5, .5, "F5"), (2, 1, "G5"), (3, 1, "Bb5")],
]
RETURN = [
    [(0, 1.5, "Ab5"), (1.5, .5, "F5"), (2, 2, "Db6")],
    [(0, 1.5, "Bb5"), (1.5, .5, "G5"), (2, 2, "Eb6")],
    [(0, .75, "F5"), (.75, .75, "Ab5"), (1.5, .5, "C6"), (2, 1.25, "Bb5"), (3.5, .5, "Ab5")],
    [(0, .75, "G5"), (.75, .75, "F5"), (1.5, 2.5, "C5")],
    [(0, 1.5, "D5"), (1.5, .5, "F5"), (2, 2, "Bb5")],
    [(0, 1.5, "E5"), (1.5, .5, "G5"), (2, 2, "C6")],
    [(0, 1.5, "D5"), (1.5, .5, "E5"), (2, 2, "A5")],
    [],
]
HORN_LINE = ["F4", "G4", "A4", "A4", "F4", "G4", "A4", "A4"]
SECTIONS = [
    ("a", ["Dm", "Dm", "G/D", "Dm", "Dm", "C/D", "G/D", "Dm"], THEME, 0),
    ("a2", ["Dm", "Dm", "G/D", "Dm", "Dm", "C/D", "G/D", "Dm"], THEME_ON, 0),
    ("b", ["Bb", "C", "A7/C#", "Dm^", "Bb", "C", "A7/C#", ("Dm^", "C7")], CLIMB, 0),
    ("c", ["Fm", "Fm", "Bb/F", "Fm", "Fm", "Eb/F", "Bb/F", "Fm"], THEME, 3),
    ("d", ["Db", "Eb", "Fm^", "Fm^", "Bb", "C", "Asus4", "A7"], RETURN, 0),
]
# Doublings the built-in parts do not have. The others are built in: trumpet_violins,
# violins_woodwinds, tutti_melody and orchestral_run.
VIOLINS = dict(voice="strings", pan=-.26, release=.3)
PARTS = {
    "violins_oboe_flute": {"layers": [VIOLINS, dict(voice="oboe", gain=.55, pan=.06),
                                      dict(voice="flute", gain=.42, pan=-.1)]},
    "violins_flute_horn": {"layers": [VIOLINS, dict(voice="flute", gain=.45, pan=-.1),
                                      dict(voice="horn", gain=.73, pan=-.15, octave=-1)]},
}
# The accompanying brass and the timpani sit at the back of the hall: more of them reaches
# the reverb and their top end is rolled off. Melody parts stay in front.
BACK_ROW = ("horn", "trumpet", "trombone", "tuba", "timpani")
BACK = dict(reverb_send=1.8, lowpass=6000)
PARTS.update({voice + "_back": {"layers": [dict(voice=voice)], "effects": BACK} for voice in BACK_ROW})
ROLES = []


class Score:
    def __init__(self, seed, unit=1):
        self.rng = random.Random(seed)
        self.unit = unit  # seconds per beat for a one-shot, 1 for a loop in beats
        self.events = []
        self.roles = []

    def vel(self, v):
        return max(1, min(127, int(round(v + self.rng.uniform(-3, 3)))))

    def note(self, role, voice, beat, length, pitch, v, gain, pan=0, release=None):
        e = dict(at=round(beat*self.unit, 4), duration=round(length*self.unit, 4), pitch=name(pitch),
                 velocity=self.vel(v), gain=gain, pan=pan)
        if voice in BACK_ROW:
            e["part"] = voice + "_back"
        else:
            e["voice"] = voice
        if release is not None:
            e["release"] = release
        self.events.append(e)
        self.roles.append(role)

    def play(self, role, part, beat, length, pitch, v, gain):
        """One note on a part: every layer of the part that can play it sounds."""
        self.events.append(dict(at=round(beat*self.unit, 4), duration=round(length*self.unit, 4), part=part,
                                pitch=name(pitch), velocity=self.vel(v), gain=gain))
        self.roles.append(role)

    def hit(self, piece, beat, v, gain, pan=0):
        if piece == "snare":
            source = dict(voice="drums", piece=piece, duration=round(.5*self.unit, 4))
        elif piece == "concert_bass_drum":
            source = dict(voice=piece, duration=round(self.unit, 4), release=1.25)
        else:
            source = dict(voice=piece, articulation="clash")
        self.events.append(dict(at=round(beat*self.unit, 4), velocity=self.vel(v), gain=gain, pan=pan, **source))
        self.roles.append("kit")

    def roll(self, beat, beats, pitch, loud, gain=.6):
        self.events.append(dict(part="timpani_back", articulation="crescendo", pitch=name(pitch),
                                at=round(beat*self.unit, 4), duration=round(beats*self.unit, 4),
                                velocity=self.vel(loud), gain=gain, pan=-.1))
        self.roles.append("timpani")

    def snare_roll(self, beat, beats, soft, loud):
        for j in range(round(beats*4)):
            self.hit("snare", beat + j*.25, soft + (loud - soft)*j/(beats*4 - 1), .5, .08)

    def run(self, beat, first, count, soft, loud):
        """A chromatic run in sixteenths for violins and flute, clarinet an octave below."""
        for j in range(count):
            self.play("run", "orchestral_run", beat + j*.25, .24, first + j, soft + (loud - soft)*j/(count - 1), .6)

    def brass(self, beat, length, tones, v, top=True, gain=.2):
        for k, p in enumerate(tones):
            self.note("trombones", "trombone", beat, length, p, v, gain, .3 - .06*k)
        if top:
            self.note("trumpet chord", "trumpet", beat, length, tones[2] + 12, v - 6, .26, .16)


def compose(seed=3):
    s = Score(seed)
    for n, (sec, chords, melody, shift) in enumerate(SECTIONS):
        tutti = sec in ("a2", "c")
        for i in range(8):
            b = (n*8 + i)*4
            final = i == 7
            pair = chords[i] if isinstance(chords[i], tuple) else (chords[i], chords[i])
            build = sec == "d" and final
            # melody: one event per note, the part supplies the doublings
            for at, length, pitch in melody[i]:
                m = midi(pitch) + shift
                on, held = b + at, length*.92
                if sec == "a":
                    s.play("melody", "trumpet_violins", on, held, m, 90, .64)
                elif sec == "a2":
                    s.play("melody", "violins_woodwinds", on, held, m, 98, .66)
                elif sec == "b":
                    s.play("melody", "violins_oboe_flute", on, held, m, 90 + 2*i, .72)
                elif sec == "c" or 2 <= i <= 5:
                    s.play("melody", "tutti_melody", on, held, m, 100, .66)
                else:
                    s.play("melody", "violins_flute_horn", on, held, m, 98, .66)
            if sec == "b":
                s.note("horn line", "horn", b, 3.8, midi(HORN_LINE[i]), 74 + 2*i, .42, -.15)
            if build:
                s.run(b, midi("A4"), 16, 72, 112)
                s.brass(b, 3.9, CHORDS["A7"][1], 92)
                s.roll(b, 4, CHORDS["A7"][0], 116)
                s.snare_roll(b + 2, 2, 50, 112)
            for h, chord in enumerate(pair):
                bass, tones = CHORDS[chord]
                hb = b + h*2
                root = bass
                while root < 45:
                    root += 12
                # ostinato: a gallop (eighth and two sixteenths) on the root; fifth and octave mark 3+3+2
                for j in range(8):
                    step = h*8 + j
                    if step % 4 == 1:
                        continue
                    pitch = root + (7 if step in (7, 14) else 12 if step == 12 else 0)
                    strong = step in (0, 6, 12)
                    s.note("ostinato", "spiccato", hb + j*.25, .22, pitch, (98 if strong else 70) + (8 if tutti else 0), .45, .28)
                # bass: the root on every eighth
                for j in range(4):
                    step = h*4 + j
                    s.note("bass", "spiccato", hb + j*.5, .42, bass, 92 if step in (0, 3, 6) else 74, .36, .36)
                # horns hold the chord while the trumpet or the woodwinds have the tune
                if sec in ("a", "a2") and h == 0:
                    for p in tones:
                        s.note("horns", "horn", b, 3.8, p, 70, .34 if sec == "a" else .26, -.15)
                if sec in ("b", "d") and not build:
                    s.note("tuba", "tuba", hb, 1.9, bass, 84, .38, .4)
            # syncopated brass chords on 3+3+2
            if tutti or (sec == "d" and i in (2, 3)):
                tones = CHORDS[pair[0]][1]
                for at in (0, 1.5, 3):
                    s.brass(b + at, .7, tones, 100 if at == 0 else 92, top=False, gain=.34)
                    s.note("tuba", "tuba", b + at, .7, CHORDS[pair[0]][0], 96, .62, .4)
            elif sec == "d" and i in (0, 1, 4, 5, 6):
                s.brass(b, 3.8, CHORDS[pair[0]][1], 90 if i < 2 else 80, top=i < 2 or i == 6)
            # timpani
            if not build:
                spots = (0, 1.5, 3) if tutti or (sec == "d" and i in (2, 3)) else (0, 3) if sec == "a" else (0, 2)
                for at in spots:
                    chord = pair[1] if at >= 2 else pair[0]
                    s.note("timpani", "timpani", b + at, 1.2, CHORDS[chord][0], 104 if at == 0 else 88, .46 if tutti else .4, -.1, .8)
            # kit: concert bass drum, snare, cymbal
            if i == 0 or (sec == "c" and i == 4):
                s.hit("orchestral_cymbal", b, 104 if sec in ("c", "a") else 92, .34, -.2)
            if not build:
                s.hit("concert_bass_drum", b, 100 if tutti else 86, .6)
                if tutti:
                    s.hit("concert_bass_drum", b + 2, 84, .6)
                    for at, v in ((1, 86), (2.75, 54), (3, 90), (3.75, 58)):
                        s.hit("snare", b + at, v, .38, .08)
                else:
                    for at in (1, 3):
                        s.hit("snare", b + at, 72 if sec == "a" else 78, .38, .08)
            if sec == "b" and final:
                s.snare_roll(b + 2, 2, 46, 104)
    ROLES[:] = s.roles
    return dict(kind="bgm", bpm=BPM, length=160, seed=seed, room=.28, reverb_seconds=2.2, parts=PARTS, events=s.events)


def intro(seed=4):
    """Two bars, played once before the loop: a hit, then a run over a dominant roll."""
    s = Score(seed, 60/BPM)
    bass, tones = CHORDS["Dm"]
    s.hit("orchestral_cymbal", 0, 108, .34, -.2)
    s.hit("concert_bass_drum", 0, 108, .8)
    s.note("timpani", "timpani", 0, 1.5, bass, 112, .6, -.1, .8)
    s.note("tuba", "tuba", 0, .6, bass, 100, .4, .4)
    s.brass(0, .6, [midi("A3"), midi("D4"), midi("G4")], 104)  # D sus4
    for p in (bass, bass + 12):
        s.note("bass", "spiccato", 0, .4, p, 108, .5, .36)
    s.run(2, midi("D4"), 24, 64, 114)
    s.brass(4, 1.9, CHORDS["Asus4"][1], 80, top=False)
    s.brass(6, 1.9, CHORDS["A7"][1], 94)
    s.roll(4, 4, CHORDS["A7"][0], 116)
    s.snare_roll(6, 2, 50, 112)
    # 2.5 s after the last beat for the tail; the loop starts at INTRO_SECONDS
    return dict(kind="sfx", length=INTRO_SECONDS + 2.5, seed=seed, parts=PARTS, room=.28, reverb_seconds=2.2, events=s.events)


def read(path):
    with wave.open(str(path)) as f:
        return np.frombuffer(f.readframes(f.getnframes()), dtype="<i2").reshape(-1, 2)/32768


if __name__ == "__main__":
    wav = Path(sys.argv[1] if len(sys.argv) > 1 else "output/ikusa.wav")
    score = compose()
    result = render(score, wav)
    if len(sys.argv) > 2:
        Path(sys.argv[2]).write_text(json.dumps(score, indent=2) + "\n", encoding="utf8")
    if len(sys.argv) > 3:
        # the intro is normalised to the loop's scale so the two join at one level
        opening = intro()
        ratio = abs(mix_project(opening)).max()/abs(mix_project(score)).max()
        opening["peak_db"] = min(0, -1 + 20*math.log10(ratio))
        render(opening, Path(sys.argv[3]))
    if len(sys.argv) > 4:
        # preview: the intro, then the loop twice
        first, loop = (read(Path(p)) for p in (sys.argv[3], wav))
        start = round(INTRO_SECONDS*RATE)
        out = np.zeros((start + 2*len(loop), 2))
        out[:len(first)] += first
        out[start:start + len(loop)] += loop
        out[start + len(loop):] += loop
        # Where the intro's tail overlaps the loop the sum can pass full scale: turn the preview down.
        over = 20*math.log10(abs(out).max()/10**(-1/20))
        if over > 0:
            out /= 10**(over/20)
            print(json.dumps({"preview_lowered_db": round(over, 2)}))
        with wave.open(sys.argv[4], "wb") as f:
            f.setnchannels(2), f.setsampwidth(2), f.setframerate(RATE)
            f.writeframes((out*32767).astype("<i2").tobytes())
    print(json.dumps({k: v for k, v in result.items() if not k.endswith("takes") and k != "adaptations"} | {"events": len(score["events"])}))
