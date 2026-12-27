"""The two pop charts. All counts, including rests, are sixteenths."""
from .band_session import guitar, hit, line, strum
from .parts import shifted


# J-Pop · Receipt in the Wash. A short repeated syllable before a long
# syncopation. Keep the upper note of the tag while the inside voices fall.
_J_HOOK = (
    ("F#m9", "- C#5 C#5 E5 C#5 B4 A4", (1,2,1,5,2,3,2)),
    ("B13", "G#4 - F#4 D#4 F#4", (6,3,2,2,3)),
    ("Emaj9", "B4 B4 G#4 F#4 E4 -", (2,1,4,2,4,3)),
    ("G#7/C", "- G#4 A4 G#4 F#4 G#4", (2,3,1,3,3,4)),
)
JPOP = {
    "intro": (
        ("E6", "-", (16,)), ("F#9/E", "- E4 G#4 A#4 B4", (6,2,2,2,4)),
        ("Am6/E", "C5 B4 - G#4 A4", (3,4,5,2,2)), ("C#m7", "G#4 E4 -", (2,5,9)),
    ),
    "verse": (
        ("Emaj9", "- B3 E4 E4 - F#4", (3,2,1,5,3,2)),
        ("G#m7", "G#4 F#4 D#4 B3 -", (3,1,3,4,5)),
        ("Amaj7", "- C#4 E4 E4 F#4 G#4", (3,2,1,5,3,2)),
        ("D9", "A4 G4 F#4 E4 -", (4,1,2,4,5)),
        ("E/G#", "- B3 E4 F#4 G#4 -", (2,3,2,2,5,2)),
        ("C#7", "G#4 F4 E4 F4 -", (3,2,1,6,4)),
        ("Dmaj7", "F#4 - A4 C#5 B4", (3,2,2,3,6)), ("Dmaj7", "-", (16,)),
    ),
    "pre": (
        ("Amaj7", "E4 G#4 C#5 B4", (3,3,6,4)), ("G#7", "G#4 F#4 G#4 C5", (3,3,4,6)),
        ("C#m9", "B4 G#4 C#5 E5", (3,3,4,6)), ("B7", "- D#5 B4 -", (4,4,3,5)),
    ),
    "chorus": _J_HOOK + (
        ("C#m9", "- E5 E5 D#5 B4 G#4", (1,2,1,5,3,4)),
        ("A#m7b5", "A#4 C#5 F#5 E5 -", (3,3,2,5,3)),
        ("Am6", "C5 A4 B4 A4 F#4", (3,3,1,3,6)), ("B7", "D#4 F#4 -", (3,5,8)),
    ),
    "bridge": (
        ("Gmaj7", "-", (16,)), ("D/F#", "A4 F#4 -", (6,4,6)),
        ("Fmaj7", "A4 G4 F4 E4", (6,2,3,5)), ("E6", "E4 -", (7,9)),
        ("Bm7", "- D4 F#4 A4", (6,2,3,5)), ("Cmaj7", "B4 D5 B4 G4", (3,3,6,4)),
        ("Amaj7", "A4 C#5 E5", (6,4,6)), ("B7", "- D#5 -", (4,3,9)),
    ),
    "return": _J_HOOK + (
        ("C#m9", "- E5 E5 G#5 F#5 E5", (1,2,1,5,3,4)),
        ("A#m7b5", "C#5 B4 A#4 C#5", (3,2,3,8)),
        ("Am6", "C5 A4 F#4 E4", (3,3,6,4)), ("E6", "G#4 E4 -", (2,8,6)),
    ),
}
# Bass and next bass attack, followed by an airy keyboard voicing.
_E = {
    "C#m7":"C#2 G#1 E3 B3 C#4 G#4", "D9":"D2 A1 F#3 C4 E4 A4",
    "A#m7b5":"A#1 E2 G#3 C#4 E4", "Cmaj7":"C2 G1 E3 B3 E4 G4",
    "E6":"E1 B1 G#3 C#4 E4", "F#9/E":"E1 C#2 A#3 C#4 E4 G#4",
    "Am6/E":"E1 A1 A3 C4 E4 F#4", "Emaj9":"E1 B1 G#3 D#4 F#4 B4",
    "G#m7":"G#1 D#2 B3 D#4 F#4", "Amaj7":"A1 E2 G#3 C#4 E4",
    "Am6":"A1 E2 F#3 C4 E4 A4", "E/G#":"G#1 B1 E3 B3 E4 G#4",
    "C#7":"C#2 G#1 B3 C#4 F4 G#4", "F#m9":"F#1 C#2 A3 C#4 E4 G#4",
    "Dmaj7":"D2 A1 F#3 A3 C#4", "G#7":"G#1 D#2 F#3 C4 D#4 G#4",
    "C#m9":"C#2 G#1 E3 B3 D#4 G#4", "B7":"B1 F#2 A3 B3 D#4 F#4",
    "B13":"B1 F#2 A3 D#4 G#4", "G#7/C":"C2 D#2 F#3 G#3 C4 D#4",
    "Gmaj7":"G1 D2 F#3 B3 D4",
    "D/F#":"F#1 A1 F#3 A3 D4", "Fmaj7":"F1 C2 E3 A3 C4",
    "Bm7":"B1 F#2 A3 D4 F#4",
}


def _chime(play, tones, at, gate, velocity, gain, pan):
    for n, p in enumerate(tones):
        play(None, at+n*.014, p, gate-n*.014, velocity-2*n, gain, pan,
             part="guitars", articulation="picking", release=.071)


def jpop(play, section, i, size, row, tempo):
    bass, fifth, *keys = _E[row[0]].split()
    hook = section in ("chorus","return")
    end = i == size-1
    intro = section in ("intro","pickup")
    hush = section == "bridge" and i < size-4
    lift = section in ("pre","bridge") and not hush
    cut = end and (lift or section == "return")
    # Tie the fourth over B7. The new third is deliberately absent
    # from the keyboard's first hit, leaving room for the resolution.
    for t, pitch, gate in line(row):
        tie = lift and i == size-2 and t == 2.5
        play(None, t, pitch, 2.5 if tie else gate*(.96 if gate>=1 else .8),
             96 if hook and gate>=1 else 86 if hook else 81, 1.45, .045,
             part="lead", key_release=.27, release=.23)
    play("finger_bass", 0, bass, 2.93 if hush or intro else .96 if hook else 1.37, 96, 1.29)
    if not (intro or hush or cut):
        high = shifted(bass,12) if bass not in ("C#2","D2") else shifted(fifth,12)
        for t, p, d in ((1.5,high,.34),(2.25 if i%2 else 2,fifth,.51),(3.25,bass,.51)):
            play("finger_bass", t, p, d, 82 if t==1.5 else 90, 1.15, release=.063)
    strokes = ((0,3.51),) if hush else ((0,1.17),(1.5,.43),(2.75,.96)) if hook else ((0,1.33),(2.5,1.17))
    for at, duration in strokes[:1] if cut else strokes:
        for k,p in enumerate(keys):
            if lift and end and p=="D#4":
                continue
            play("dx7_epiano_1_hexter", at+.009*k, p, duration, 71 if hook else 66, .58, -.34)
    if intro or hush or (section == "verse" and end):
        # Let the piano finish the second bar without a competing attack.
        pattern = (((0,1), (.75,2), (1.5,0), (2.75,1), (3.25,2)),
                   ((0,2), (.5,1)), ((1.75,0), (2.5,1)), ((1.75,0), (2.25,2), (3,1)))[i%4]
        for t,k in pattern:
            _chime(play, [keys[k]], t, .83, 76 if not k else 71, .46, .38)
    elif not cut:
        times = ((.75,2.5,3.5), (1.25,1.75), (.75,3.25,3.75), (1.5,2.75))[i%4]
        for n,t in enumerate(times):
            if n==1 and (not hook or i%4==2):
                play(None, t, None, .13, 75, .48, .53, part="guitars", articulation="ghost_note")
            else:
                _chime(play, keys[-3:] if n%2 else keys[-2:][::-1], t,
                       .42 if t<3.5 and n==0 else .23, 77 if n==2 else 72, .49, .53)
    if hook and i in (0,4):
        # Carry a common tone above the changing chords.
        play("strings", 0, "C#5" if i else "F#4", 7.77 if i+1<size else 3.75, 67, .41, -.33)
    if intro or hush or cut:
        if intro and i==3:
            hit(play,"snare_ghost",3.25,69,.64)
            hit(play,"snare",3.75,93,.85)
        elif cut and section=="pre":
            hit(play,"kick",0,102,1.29)
            hit(play,"cross_stick",1,89,.78)
        return
    for t in ((0,.75,2,3.25) if hook and not i%2 else (0,1.5,2.75) if i%2 else (0,1.75,2.5)):
        hit(play,"kick",t,99,1.34)
    for t in (1,3):
        hit(play,"snare" if hook or lift else "cross_stick",t+.034,95,.85)
    for n in range(8):
        hat = "open_hat" if hook and n==7 else "closed_hat"
        hit(play,hat,n/2+.025*(n%2),71 if n%2 else 53,.41,.34,-.29)
    if hook and not i:
        hit(play,"crash",0,87,.56,2,.36)
    if i%2:
        hit(play,"snare_ghost",2.76,56,.64)
    if section=="verse" and end:
        hit(play,"high_tom",3.5,88,.86)


# Britpop · Half a Sunday. A piano verse passes the top line to the
# guitar. Let the top strings ring over the changes in the bass.
_B_HOOK = (
    ("Dadd4", "A4 G4 F#4 D4", (8,2,2,4)),
    ("Am7", "- E4 G4 A4 C5", (2,2,2,6,4)),
    ("Cadd9", "D5 C5 B4 G4", (7,3,2,4)),
    ("Em7", "A4 G4 -", (3,8,5)),
)
BRITPOP = {
    "verse": (
        ("Gadd9", "- D4 D4 G4 A4", (4,3,1,6,2)),
        ("Em7", "B4 G4 E4 -", (6,2,4,4)),
        ("Fmaj7", "- C4 E4 G4 A4", (4,3,1,6,2)),
        ("C/E", "G4 E4 -", (7,2,7)),
        ("G", "- D4 D4 G4 B4", (4,3,1,6,2)),
        ("Bm7", "A4 F#4 E4 D4", (5,3,2,6)),
        ("Am7", "E4 G4 C5 B4", (2,2,8,4)),
        ("Cm/Eb", "Bb4 G4 -", (4,5,7)),
    ),
    "pre": (
        ("G/D", "B4 G4 A4", (6,6,4)), ("Cadd9", "C5 G4 A4", (6,6,4)),
        ("A7/C#", "C#5 E5 D5 A4", (4,3,1,8)), ("C/D", "G4 F#4 -", (4,6,6)),
    ),
    "chorus": _B_HOOK + (
        ("Ebmaj7", "Bb4 C5 D5", (8,2,6)), ("Cadd9", "E5 D5 C5 G4", (5,3,4,4)),
        ("G", "B4 D5 A4", (6,6,4)), ("D7", "F#4 -", (8,8)),
    ),
    "middle": (
        ("Bm7", "- B3 G4", (6,2,8)), ("Cmaj7", "E4 -", (7,9)),
        ("G/B", "D4 G4 A4 B4", (2,2,4,8)), ("Bb", "Bb4 F4 -", (5,5,6)),
        ("Dm7", "A4 G4 A4 C5", (5,1,6,4)), ("C/E", "G4 E4 G4", (8,4,4)),
        ("Cadd9", "C5 B4 A4 E4", (4,2,6,4)), ("Dsus", "-", (16,)),
    ),
    "return": _B_HOOK + (
        ("Ebmaj7", "Bb4 C5 G5", (8,2,6)), ("F", "F5 C5 A4 G4", (6,2,4,4)),
        ("C/E", "E4 G4 C5", (3,3,10)), ("Em7", "B4 G4 -", (4,9,3)),
    ),
    "turn": (
        ("Gm", "- D4 G4 Bb4", (6,2,4,4)), ("F", "A4 G4 F4", (8,4,4)),
        ("C/E", "E4 G4 -", (3,7,6)), ("D7", "A4 F#4 -", (2,7,7)),
    ),
}
_G = {
    "Bm7":"B1 B2 F#3 A3 D4 F#4", "C/D":"D2 D3 G3 C4 E4", "Dm7":"D2 D3 A3 C4 F4",
    "Gadd9":"G1 G2 B2 D3 A3 B3 G4", "G":"G1 G2 B2 D3 G3 B3 G4",
    "Em7":"E1 E2 B2 E3 G3 D4 E4", "Fmaj7":"F1 F2 A2 C3 A3 C4 E4",
    "C/E":"E1 E2 C3 E3 G3 C4 E4",
    "Am7":"A1 A2 E3 G3 C4 E4", "Cm/Eb":"Eb2 Eb3 G3 C4 Eb4", "G/D":"D2 D3 G3 B3 G4",
    "Cadd9":"C2 C3 E3 G3 D4 G4", "A7/C#":"C#2 C#3 E3 G3 C#4 E4",
    "Dsus":"D2 D3 A3 D4 G4", "Dadd4":"D2 D3 F#3 A3 D4 G4",
    "G/B":"B1 B2 D3 G3 D4 G4", "Ebmaj7":"Eb2 Eb3 G3 Bb3 D4",
    "D7":"D2 D3 A3 C4 F#4", "Cmaj7":"C2 C3 E3 G3 B3 E4",
    "Bb":"Bb1 Bb2 F3 Bb3 D4 F4", "F":"F1 F2 C3 F3 A3 C4 F4",
    "Gm":"G1 G2 D3 G3 Bb3 G4",
}


def britpop(play, section, i, size, row, tempo):
    bass, *shape = _G[row[0]].split()
    hook = section in ("chorus","return")
    hush = section in ("pickup","turn") or section=="middle" and i < size-3
    # The last bar before the reprise belongs to the drummer alone.
    if section=="middle" and i==size-1:
        for step,drum in ((0,"kick"), (4,"snare"), (7,"snare_ghost"), (9,"high_tom"),
                          (11,"high_tom"), (12,"low_tom"), (14,"low_tom")):
            hit(play,drum,step/4,61 if "ghost" in drum else 103,1.04)
        return
    if hush:
        for n,k in enumerate((0,2,-1,-2,1,-1)):
            play("acoustic_guitar", (0,.52,1,1.54,2.5,3.03)[n], shape[k], 1.34, 71, .92, -.36)
    else:
        strokes = ((0,1.32), (1.53,.33), (2,.71), (3.02,.39), (3.54,.33)) if i%2==0 else (
            (0,.74), (1,.35), (1.54,1.17), (3,.77))
        for n,(t,gate) in enumerate(strokes):
            strum(play,shape,t,gate,93 if hook else 82,.98,-.64,up=t%1>.45)
    play("finger_bass",0,bass,3.79 if hush else 1.84,95,1.23)
    if not hush:
        play("finger_bass",2,bass,1.31 if i%2 else 1.79,88,1.16)
        if i%2 and not (section=="pre" and i==size-1):
            play("finger_bass",3.5,shifted(bass,7),.42,82,1.09)

    # Lower notes of the electric are picked first. On the right a much
    # slower sweep keeps ringing under the acoustic upstrokes on the left.
    if hook or section=="pre":
        for k,p in enumerate(shape[-3:]):
            _chime(play,[p],.024+.042*k,3.54-k*.05,75,.44,.72)
        if hook:
            low = "C3" if row[0]=="C/E" else shape[0]
            play(None, .015, low, 3.86, 91, .67, -.41, part="guitars",
                 articulation="power_chord", strum_ms=19, include_octave=False, release=.11)
            strum(play,shape[-4:],2.06,1.76,77,.67,.49)
            if section=="return" or i>=4:
                play("strings",.05,shape[-2],3.94,68,.48,.27)
    elif section=="verse" and i%2:
        _chime(play,shape[-3:],.56,2.26,66,.51,.68)

    if not hook:
        for t,p,gate in line(row):
            play(None,t,p,gate*.94,86 if not hush else 76,1.31,.04,part="answer",release=.27)
        if section=="verse" and i in (1,3,7):
            # A short reply, followed by two beats of accompaniment.
            note = {1:"G4",3:"E4",7:"G4"}[i]
            guitar(play,tempo,3,note,.9,82,bend=2 if i==7 else 0,approach=2 if i!=7 else 0,
                   pan=.22,gain=.51)
        elif section=="turn" and i==2:
            guitar(play,tempo,2.54,"C5",1.34,86,approach=3,vibrato=21,gain=.7)
    else:
        notes = list(line(row))
        for n,(t,p,d) in enumerate(notes):
            if (i,n) in ((0,2),(2,1)):
                continue
            move = ()
            if (i,n) in ((0,1),(2,0)):
                at,target,gate = notes[n+1]
                move = ((at-t,target,"pull_off"),)
                d += gate
            bend = 2 if i==6 and n==1 and section=="chorus" else 0
            guitar(play,tempo,t,p,d-.064,88 if n else 93,approach=2 if (i,n)==(0,0) else 0,
                   moves=move,bend=bend,vibrato=22 if d>=1.5 else 0,gain=.76)
        if i in (3,7):
            for t,p in zip((2.81,3.26,3.62),shape[-3:]):
                play(None,t,p,.58,78,.85,-.13,part="answer",release=.22)

    if hush:
        return
    for t in ((0,1.5,2,3.5) if hook and i%2 else (0,2,2.5) if i%2 else (0,2)):
        hit(play,"kick",t,103 if hook else 97,1.62 if hook else 1.34)
    for t in (1,3):
        hit(play,"snare",t+.041,110 if hook else 86,1.17 if hook else 1,.71)
    for k in range(8):
        hit(play,"ride" if hook else "closed_hat",k*.5,72 if not k%2 else 55,.45,.53,-.31)
        if hook and k%2:
            play("tambourine",k*.5+.035,None,.38,77,.44,.5,articulation="hit",release=.16)
    if hook and i in (0,4):
        hit(play,"crash",0,99,.82,2.98,.21)
    if hook and i==3:
        hit(play,"snare_ghost",2.75,70,.61)
        hit(play,"low_tom",3.56,91,.81)
    if section=="pre" and i==size-1:
        hit(play,"low_tom",3.55,96,1.03)
