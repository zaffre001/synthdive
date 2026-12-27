"""The 178 BPM version of J-Rock, retained for the listening room."""
from synthdive.band_session import hit, write_chart
from synthdive.parts import key, shifted
from synthdive.rock_forms import _lead, _power

PLAN = [("hook", 4), ("verse", 8), ("pre", 4), ("chorus", 8),
        ("break", 4), ("solo", 4), ("return", 8)]


def score():
    return write_chart("jrock", 0, 178, PLAN, JROCK, jrock)


# First Signal. The three-plus-three-plus-two accents of the hook trade places
# with the running bass. The refrain arrives on the relative major.
_J_CHORUS = (
    ("D", "A4 D5 C#5 D5 A5 F#5", (2,3,1,4,3,3), {0:"slide",2:"hammer_on",4:"pull_off"}),
    ("B7", "D#5 F#5 B4 - F#4", (3,3,6,2,2), {0:"hammer_on"}),
    ("Em", "G4 B4 E5 D5 B4", (2,2,6,2,4), {2:"bend",3:"slide"}),
    ("Gm6", "Bb4 A4 G4 - A4", (4,2,5,3,2), {0:"pull_off",1:"slide"}),
)
JROCK = {
    "hook": (
        ("Bm", "F#5 D5 B4 - D5 E5 F#5", (3,2,3,1,2,1,4), {0:"pull_off",3:"hammer_on",4:"hammer_on"}),
        ("G", "B4 G4 - B4 A4 D5", (3,3,2,3,1,4), {0:"slide",3:"slide"}),
        ("C#dim", "E5 G5 E5 C#5 - E5", (2,1,3,4,3,3), {0:"hammer_on",1:"pull_off"}),
        ("F#7", "F#5 E5 C#5 A#4 -", (6,2,3,2,3), {0:"bend",2:"slide"}),
    ),
    "verse": (
        ("Bm", "- B3 D4 F#4 - F#4", (3,2,1,4,3,3), {1:"hammer_on"}),
        ("F#m/C#", "E4 - C#4 E4 A4", (4,3,2,3,4), {1:"slide"}),
        ("D", "- F#4 A4 F#4 D4 F#4", (2,3,1,3,3,4), {0:"hammer_on",1:"pull_off"}),
        ("G", "B4 G4 -", (5,6,5), {0:"slide"}),
        ("Cmaj7", "- G4 B4 E5 B4 -", (3,2,1,4,4,2), {0:"hammer_on"}),
        ("D/F#", "A4 C#5 - A4 F#4", (3,5,2,3,3), {0:"slide",2:"pull_off"}),
        ("G", "G4 B4 D5 G5 F#5", (2,2,3,5,4), {1:"hammer_on",3:"pull_off"}),
        ("A7", "E5 C#5 B4 A4 -", (3,3,2,4,4), {0:"slide",2:"pull_off"}),
    ),
    "pre": (
        ("Em7", "D5 B4 G4", (7,3,6), {0:"scoop",1:"slide"}),
        ("D/F#", "F#4 A4 D5 -", (3,3,8,2), {0:"slide",2:"half"}),
        ("Em", "- B4 D5 E5 G5", (2,3,3,2,6), {1:"hammer_on"}),
        ("A7", "- F#5 E5 C#5 -", (2,4,4,3,3), {0:"pull_off"}),
    ),
    "chorus": _J_CHORUS + (
        ("Bm7", "F#4 A4 D5 F#5 E5 D5", (2,3,1,4,3,3), {0:"slide",3:"pull_off",4:"pull_off"}),
        ("G", "B4 D5 B4 G4 -", (3,2,3,5,3), {0:"hammer_on",1:"pull_off"}),
        ("A", "A4 C#5 E5 A5", (3,3,2,8), {0:"slide",3:"bend"}),
        ("A#dim7", "G5 E5 C#5 A#4 -", (2,5,3,3,3), {0:"pull_off",2:"slide"}),
    ),
    "break": (
        ("Bm", "- F#4 D4", (6,5,5)), ("E7/G#", "B3 - D4", (5,7,4)),
        ("Em", "E4 G4 B4 -", (3,3,6,4), {0:"hammer_on"}),
        ("F#7", "A#4 C#5 F#5 -", (3,3,7,3), {0:"slide",2:"bend"}),
    ),
    "solo": (
        ("Gmaj7/B", "B4 D5 B4 A4 F#4 B4 D5 F#5", (2,1,1,2,2,2,2,4), {0:"hammer_on",1:"pull_off",3:"slide",5:"slide"}),
        ("F#m/A", "A5 F#5 E5 D5 C#5 A4", (5,1,2,3,2,3), {0:"bend",1:"pull_off",2:"pull_off",4:"slide"}),
        ("E/G#", "B4 E5 G#5 E5 D5 B4 E5", (2,2,2,2,2,2,4), {0:"slide",2:"pull_off",4:"pull_off"}),
        ("A7", "E5 - C#5 A4", (9,2,3,2), {0:"relax",1:"slide"}),
    ),
    "return": _J_CHORUS + (
        ("F#m/A", "A4 D5 C#5 C#5 F#5 A5", (2,3,1,4,3,3), {0:"slide",1:"pull_off",4:"hammer_on"}),
        ("E/G#", "G#5 E5 D5 B4 -", (5,2,3,4,2), {0:"pull_off",2:"slide"}),
        ("A7", "- C#5 E5 G5 E5", (2,3,3,5,3), {0:"slide",2:"pull_off"}),
        ("D", "F#5 D5 A4 -", (6,5,2,3), {0:"bend",1:"slide"}),
    ),
}

# Bass, low guitar root, chord third or colour for the upper reply.
_BM = {
    "Bm":"B1 B2 D4", "Gmaj7/B":"B1 G2 F#4", "A#dim7":"Bb1 C#3 E4", "G":"G1 G2 B3", "Em7":"E1 E2 G3", "C#dim":"C#2 C#3 G3", "F#7":"F#1 F#2 A#3",
    "F#m/C#":"C#2 F#2 A3", "D":"D2 D3 F#4", "Em":"E1 E2 G3", "Bm7":"B1 B2 A3", "Cmaj7":"C2 C3 E4", "E7/G#":"G#1 E2 D4",
    "A7":"A1 A2 G4", "D/F#":"F#1 D3 A3", "B7":"B1 B2 D#4", "Gm6":"G1 G2 Bb3",
    "A":"A1 A2 C#4", "F#m/A":"A1 F#2 C#4", "E/G#":"G#1 E2 B3",
}


def jrock(play, section, i, size, row, tempo):
    bass, root, color = _BM[row[0]].split()
    big = section in ("chorus","return")
    quiet = section in ("break","pickup")
    half = section == "pre"
    stop = i == size-1 and section in ("pre","break","solo","verse")
    level = 77 if quiet and i < 2 else 79 if section == "verse" else 95 if big else 91
    _lead(play, row, tempo, level, lift=.044 if big else .074)
    # Cut the rapid sixteenths completely in the breakdown.
    if quiet:
        play("piano", 0, shifted(bass,12), 3.3, 72, .86, -.21)
        play("piano", 1.5, color, 1.94, 81, .78, .31)
        hit(play,"kick",0,84,.88)
        hit(play,"cross_stick",2,83,.74)
    else:
        # The bass answers the top voice with octave jumps and fifths.
        high = shifted(bass, 12 if key(bass)<=36 else -12)
        fifth = shifted(bass, 7)
        if row[0] == "C#dim":
            high = fifth = "G2"
        elif row[0] == "F#m/C#":
            high, fifth = "F#2", "A1"
        elif row[0] == "A#dim7":
            fifth = "E2"
        rhythm = (0,1.5,2.5) if half else (0,.5,1,1.5,2,2.5,3,3.5) if big else (0,.75,1,1.5,2.5,3,3.5)
        for k, t in enumerate(rhythm):
            if stop and t >= 3:
                continue
            p = high if k == 3 or (k == 5 and i%2) else fifth if k == 6 else bass
            gate = .74 if half else .38 if big else .21 if t == .75 else .39
            play("pick_bass", t, p, gate, 100 if not k else 89, 1.28, release=.057)
        if half:
            strokes = (.5,1.5,2.5,3.5)
        elif big:
            strokes = (0,1.5,2.75) if not i%2 else (0,.75,2,3)
        elif section == "verse":
            strokes = (0, .5, 1.5, 2, 2.5) if i%2 == 0 else (0, 1, 1.5, 3)
        else:
            strokes = (0,.5,.75,1.5,2,2.5,3,3.5)
        for k,t in enumerate(strokes):
            if stop and t >= 3:
                continue
            accent = t in (0,1.5,3)
            mute = (section == "verse" and t != 0) or not (big or half or accent) or row[0] == "C#dim"
            gate = (strokes[k+1] if k+1<len(strokes) else 4)-t
            _power(play,t,root,.16 if mute else gate-.095,99 if accent else 82,-.64,mute=mute)
            if big:
                if not k:
                    _power(play,.021,root,3.76,93,.67,gain=.72)
            elif accent and not mute and section != "verse":
                _power(play,t+.021,root,gate-.125,89,.67,gain=.6)
        if row[0] in ("A#dim7", "Gm6", "B7"):
            play("piano", .03, color, 2.8, 84, .8, -.2)
        if section in ("return","hook"):
            for k,t in enumerate((0,1.5,3)):
                play("piano",t,shifted(color,12 if k==1 else 0),.67,82,.58,.26)
        kicks = (0,2.75) if half else (0,.75,1.5,2,2.5,3.5) if big else (0,1.5,3)
        for t in kicks:
            if not stop or t<3:
                hit(play,"kick",t,98,1.29)
        for t in ((2,) if half else (1,3)):
            if not stop or t < 3:
                hit(play,"snare",t+.008,103,1.06,.49)
        for k in range(4 if half else 8):
            if stop and k>=6:
                continue
            hat = "ride" if big else "open_hat" if k==7 else "closed_hat"
            hit(play,hat,k if half else k/2,74 if k%2==0 else 56,.33,.36,-.28)
        if i in (0,4) and section in ("hook","chorus","solo","return"):
            hit(play,"crash",0,93,.56,2.7,.3)
    if stop:
        for k,piece in enumerate(("high_tom","snare","low_tom")):
            hit(play,piece,3+k*.25,85+k*7,.77,.32,.34-k*.31)
