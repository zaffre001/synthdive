"""Two independent band scores. Each bar names the harmony, line and fingering."""
from .band_session import guitar, hit, line
from .frets import GUITAR
from .parts import key, shifted


def _high_sustain(note, beat, fast):
    """Shape only a held upper note, after the last fret change of the run."""
    last = (note.get("moves") or [{}])[-1]
    bend = note.get("bend_semitones", 0)
    pitch = GUITAR[note["string"]-1] + last.get("fret", note["fret"]) + bend
    start = last.get("at", 0) + last.get("slide_ms", 0)/1000/beat
    span = note["duration"] - start
    if pitch < 69 or span*beat < .40:
        return

    # Each point gives the fraction of the remaining hold, a pitch adjustment
    # in cents and the change in pickup level in dB. Leave the pick intact.
    note["release"] = .14
    note["pick_contact"] = .84
    note["pickup_texture"] = .97 if fast else .86
    if bend:
        if "bend_release_at" in note:
            points = ((.23,0,-.4), (.43,-5,.3), (.60,10,-.5),
                      (.75,-5,-1), (.91,0,-5), (1,-5,-22))
        else:
            points = ((.29,0,0), (.47,5,-.7), (.63,-4,-1.6),
                      (.78,3,-2.1), (.91,-4,-4), (1,-13,-12))
    elif last.get("technique") == "slide" and not fast and pitch == 76:
        # The first refrain slides out quietly, the reprise bends back.
        target = 9 if note["fret"] == 9 else 10
        note["moves"].append(dict(at=round(note["duration"]-.43, 5), technique="slide",
                                  fret=target, slide_ms=min(117, round(310*beat, 2)), strength=.31))
        # The vibrato now belongs to the held fret before the slide off.
        for k in ("vibrato_cents", "vibrato_hz", "vibrato_delay_ms"):
            note.pop(k)
        points = ((.12,-4,-.5), (.24,-10,-1.6), (.32,13,-1), (.42,-9,-4),
                  (.51,25,-3), (.60,-5,-5.4), (.69,31,-5), (.78,0,-8.8),
                  (.85,0,-11), (.95,0,-19), (1,0,-30))
    else:
        # Small, uneven changes of finger pressure with a quieter last cycle.
        note["vibrato_cents"] = 12 if fast else 15
        note["vibrato_delay_ms"] += 48
        points = ((.12,0,-.6), (.30,-8,-2.9), (.42,12,-1.9), (.57,-6,-4.6),
                  (.70,17,-3.8), (.84,-4,-6.4), (.93,3,-8.8), (1,-16,-19))
    note["sustain_curve"] = [[0, 0, 0]]
    if start:
        note["sustain_curve"].append([round(start, 6), 0, 0])
    note["sustain_curve"].extend([min(note["duration"], round(start+span*t, 6)), cents, db]
                                  for t, cents, db in points)


def perform_lead(score, name):
    """Shape the new rock takes after tracking, leaving the band's takes intact."""
    fast = name == "jrock"
    beat = 60/score["bpm"]
    brushes = []
    for note in score["events"]:
        if note.get("part") != "lead":
            continue
        at, gate = note["at"], note["duration"]
        bend = note.get("bend_semitones")
        moves = note.get("moves", [])
        short = not bend and not moves and gate < .61
        if not bend and not short:
            # Use the SG pickup for the whole run. The other DI adds just
            # the pick edge and the sound of lifting the fretting finger.
            note.pop("articulation")
        accent = bend or at % 4 == 0
        velocity = note["velocity"] + (10 if bend else 4 if accent else -6 if gate < .6 else 0)
        note.update(velocity=velocity, pick_contact=1 if accent else .84,
                    attack=.0004 if accent else round(.002+max(0, 95-velocity)*.00032, 5),
                    release=.083 if fast else .106)
        if short:
            # A clipped answer keeps the entire bright pick sample.
            del note["pick_contact"]
            note["attack"] = .0034
            continue
        # Let the tone carry across the shorter notes leading into a hold.
        highest = max([note["fret"]+(bend or 0)] + [m["fret"] for m in moves])
        if GUITAR[note["string"]-1]+highest >= 69:
            note["pickup_texture"] = .59 if fast else .52
        if bend:
            # Relax the hand before the next pick. Short hooks get one
            # oscillation, while the longer solo bends can open up fully.
            relax = "bend_release_at" in note
            if relax:
                if fast:
                    release, depth, speed, delay = (.62,49,6.08,239) if bend == 1 else (.66,55,5.54,254)
                else:
                    release, depth, speed, delay = (.71,51,5.60,318) if bend == 3 else (.68,58,5.06,297)
                note["bend_release_at"] = round(max(.31/beat, gate*release), 5)
            elif bend == 1:
                depth, speed, delay = (38, 5.27, 281) if fast else (41, 4.74, 352)
            elif fast and gate < 2:
                depth, speed, delay = 49, 5.92, 229
            else:
                depth, speed, delay = (64, 5.63, 262) if fast else (54, 5.35, 301)
            # Leave the empty beat before the Britrock reprise untouched.
            if at > .2 and bend != 3 and (relax or gate > 1.8):
                for pitch, advance, v in (("G3", .026, 52), ("B3", .013, 65)):
                    brushes.append(dict(part="lead", articulation="ghost_note", pitch=pitch,
                                        velocity=v, gain=.37, release=.014, pan=note["pan"],
                                        at=round(at-advance/beat, 5), duration=round(.018/beat, 5)))
        else:
            last = moves[-1] if moves else {}
            held = (gate-last.get("at", 0))*beat-last.get("slide_ms", 0)/1000
            if held < .34:
                continue
            if last.get("technique") == "slide":
                depth, speed, delay = (40, 5.76, 128) if fast else (49, 4.89, 212)
            elif held >= .54:
                depth, speed, delay = (43, 5.45, 147) if fast else (39, 5.24, 184)
            else:
                depth, speed, delay = 27, 5.83 if fast else 4.98, 132
        note.update(vibrato_cents=depth, vibrato_hz=speed, vibrato_delay_ms=delay)
        _high_sustain(note, beat, fast)
    score["events"].extend(brushes)


def _lead(play, row, tempo, level, *, lift=.05, pan=.07, gain=.91, tie=0, expressive=True):
    """Group written pitches by pick. A move number indexes its starting note."""
    notes = list(line(row[:3]))
    actions = row[3] if len(row) == 4 else {}
    i = 0
    while i < len(notes):
        start, pitch, gate = notes[i]
        action = actions.get(i)
        bend = 1 if action in ("half", "half_release") else 2 if action in ("bend", "relax") else 0
        accent = 8 if bend else 3 if not i else -3 if gate <= .5 else 0
        moves = []
        while actions.get(i) in ("slide", "hammer_on", "pull_off"):
            t, next_pitch, length = notes[i+1]
            moves.append((t-start, next_pitch, actions[i]))
            gate = t+length-start
            i += 1
        release = max(.31*tempo/60, gate*.67) if action in ("relax", "half_release") else None
        if i == len(notes)-1:
            gate += tie
        sustain = notes[i][2]
        vibrato = 41 if bend else 28 if sustain >= 1.25 else 15 if sustain >= 1 else 0
        if not expressive:
            vibrato = 0  # The two new takes use wall-clock timing in perform_lead.
        guitar(play, tempo, start, pitch, gate-min(gate*.19, lift), level+accent, pan=pan, gain=gain,
               moves=moves, bend=bend, vibrato=vibrato, release_at=release,
               approach=2 if action == "scoop" else 0)
        i += 1


def _power(play, t, pitch, length, velocity, pan, *, mute=False, gain=.82):
    opts = dict(articulation="palm_mute" if mute else "power_chord", release=.045 if mute else .09)
    if not mute:
        opts["strum_ms"] = 12 if pan < 0 else 17
    play(None, t, pitch, length, velocity, gain, pan, part="guitars", **opts)


# J-Rock · Salt on the Lens. The refrain delays its third accent through
# beat three. Each new arrival changes the space before this same four-bar line.
_J_HOOK = (
    ("Bm", "F#4 A4 B4 - A4", (2,2,7,3,2), {0:"slide",1:"hammer_on"}),
    ("G", "B4 B4 A4 F#4 G4 -", (3,1,3,1,5,3), {1:"pull_off",3:"hammer_on"}),
    ("Bm/F#", "F#4 - D4 E4 F#4 A4", (5,1,2,2,2,4), {1:"hammer_on",3:"slide"}),
    ("A", "C#5 B4 A4 -", (6,2,4,4), {0:"bend",1:"pull_off"}),
)
JROCK = {
    "intro": (
        ("D5", "-", (16,)), ("E5", "- A3 D4 E4 -", (5,2,3,2,4), {0:"slide"}),
        ("G", "B3 D4 - B3", (3,4,7,2)), ("A", "C#4 E4 -", (2,4,10)),
    ),
    "verse": (
        ("Bm", "-", (16,)), ("Bm/A", "- F#3 A3 B3 B3", (6,2,2,2,4)),
        ("G", "D4 - D4 B3 A3", (5,1,3,2,5)), ("Gm", "-", (16,)),
        ("D", "- A3 D4 D4 F#4", (3,2,3,2,6)), ("F#m", "E4 - C#4 B3", (6,4,2,4)),
        ("F#7", "A#3 C#4 E4 -", (2,3,6,5)), ("Bm", "-", (16,)),
    ),
    "pre": (
        ("Cadd9", "- B3 G4 F#4 E4", (4,2,5,1,4)),
        ("Em", "D4 B3 D4 G4", (3,2,3,8)),
        ("Asus", "A4 B4 A4 D5", (3,3,4,6)),
        ("A", "- C#5 -", (4,5,7)),
    ),
    "chorus": _J_HOOK + (
        ("D", "F#4 A4 D5 - C#5", (2,2,7,3,2), {1:"slide"}),
        ("Cadd9", "D5 E5 D5 C5 G4", (3,1,3,3,6), {1:"pull_off"}),
        ("Bm", "B4 A4 F#4 -", (6,2,5,3)), ("E5", "-", (16,)),
    ),
    "interlude": (
        ("Bm", "-", (16,)), ("E5", "- D4 E4 A4 -", (3,2,3,4,4), {0:"hammer_on"}),
        ("G", "B4 A4 D4 -", (2,3,6,5)), ("F#7", "-", (16,)),
    ),
    "verse2": (
        ("D", "- F#3 F#3 A3 B3", (2,3,1,3,7)), ("D/A", "D4 F#4 E4 -", (3,3,4,6)),
        ("G", "-", (16,)), ("D/F#", "- A3 B3 D4", (8,2,2,4)),
    ),
    "pre2": (
        ("Em", "E4 G4 F#4 E4 B3", (3,3,1,3,6)), ("Cadd9", "C4 E4 G4 B4", (2,2,4,8)),
        ("Asus", "A4 - E4 D5", (5,3,2,6)), ("A", "- C#5 B4 A4 -", (4,3,2,2,5)),
    ),
    "chorus2": _J_HOOK + (
        ("Gmaj7", "D5 C#5 B4 F#4", (7,1,4,4), {0:"pull_off"}),
        ("E", "G#4 B4 G#4 E4 -", (3,3,2,4,4)), ("G", "B4 D5 B4", (4,10,2), {1:"half"}),
        ("F#m", "A4 -", (7,9)),
    ),
    "break": (
        ("Gmaj7", "-", (16,)), ("Bm/F#", "-", (16,)),
        ("Em", "- E4 D4 B3", (8,3,1,4)), ("Bb", "Bb3 D4 -", (6,4,6)),
    ),
    "solo": (
        ("D", "F#4 A4 D5 C#5 A4", (2,2,6,2,4), {0:"hammer_on",1:"slide",3:"pull_off"}),
        ("Bb", "Bb4 D5 E5 F5 E5 D5", (3,3,2,4,2,2), {0:"slide",3:"pull_off",4:"pull_off"}),
        ("Em", "G5 F#5 E5", (9,3,4), {0:"half_release",1:"pull_off"}),
        ("F#7", "-", (16,)),
    ),
    "return": _J_HOOK + (
        ("D", "F#4 A4 D5 - F#5", (2,2,7,3,2), {1:"slide"}),
        ("G", "E5 D5 B4 A4 G4", (3,1,3,3,6), {0:"pull_off"}),
        ("C#dim", "E4 A4 C#5 E5", (3,3,3,7), {0:"slide"}),
        ("D", "D5 -", (11,5), {0:"relax"}),
    ),
    "turn": (
        ("D/C", "-", (16,)), ("G/B", "B3 D4 - B3", (3,4,7,2)),
        ("Bb", "Bb3 F4 D4 -", (3,3,6,4)), ("A", "-", (16,)),
    ),
}

# Bass, low guitar and one upper string, which can move against the fifth.
_D = {
    "Bm/A":"A1 B2 D4", "F#m":"F#1 F#2 A3", "Bm/F#":"F#1 B2 D4", "C#dim":"C#2 C#3 E4",
    "D5":"D2 D3 A3", "D":"D2 D3 F#4", "D/A":"A1 D3 F#4", "D/F#":"F#1 D3 F#4",
    "D/C":"C2 D3 F#4", "Bm":"B1 B2 D4", "E5":"E1 E2 B3", "E":"E1 E2 G#3",
    "Em":"E1 E2 G3", "G":"G1 G2 B3", "G/B":"B1 G2 D4", "Gm":"G1 G2 Bb3",
    "Gmaj7":"G1 G2 F#4", "A":"A1 A2 C#4", "Asus":"A1 A2 D4",
    "F#7":"F#1 F#2 A#3", "Cadd9":"C2 C3 D4", "Bb":"Bb1 Bb2 D4",
}

# Sixteenth positions. The first chorus has air, the second is pushed,
# and a whole bar of drums finally answers the solo.
_FILLS = {
    "intro": ((9,"snare"), (12,"low_tom"), (14,"low_tom")),
    "pre": ((7,"high_tom"), (9,"low_tom"), (10,"snare")),
    "pre2": ((9,"snare_ghost"), (11,"snare"), (12,"snare"), (14,"high_tom"), (15,"snare")),
    "chorus": ((6,"low_tom"), (10,"snare"), (11,"snare_ghost"), (14,"snare")),
    "solo": ((0,"kick"), (2,"snare"), (3,"snare_ghost"), (5,"high_tom"), (7,"snare"),
             (8,"kick"), (10,"low_tom"), (11,"low_tom"), (12,"snare")),
    "turn": ((12,"kick"), (14,"snare")),
}


def jrock(play, section, i, size, row, tempo):
    bass, root, color = _D[row[0]].split()
    last = i == size-1
    hook = section in ("chorus", "chorus2", "return")
    pre = section in ("pre", "pre2")
    quiet = section in ("break", "pickup")
    launch = last and section == "solo"
    solo = section == "solo"
    half = section == "verse" and i < 4 or pre and section == "pre"
    end = 2.5 if last and pre else 2 if last and section in ("turn", "chorus2") else 4
    _lead(play, row, tempo, 94 if hook or solo else 81, lift=.06,
          gain=.95 if solo else .82 if hook else .51, tie=1 if pre and i == 2 else 0,
          expressive=False)
    if quiet:
        for n, note in enumerate((root, shifted(root, 7), color, shifted(root, 12))):
            play(None, n*.75, note, 2.23-.21*n, 68, .12, -.46 if n%2 else .46,
                 part="guitars", articulation="picking", release=.15)
        if i >= 2:
            play("pick_bass", 0, bass, 2.91, 89, 1.22)
            hit(play, "kick", 0, 92, 1.54)
            for t in ((1.5, 2, 3.5) if last else (2,)):
                hit(play, "low_tom", t, 94, .96)
        return

    fill = _FILLS.get(section, ()) if last else ()
    for step, drum in fill:
        hit(play, drum, step/4, 59 if drum == "snare_ghost" else 96+step%5*4,
            1.65 if drum == "kick" else 1.15, pan=.38 if drum == "high_tom" else -.28 if drum == "low_tom" else 0)
    if launch:
        return
    if row[0] == "C#dim":
        # A normal power chord would put a perfect fifth over the leading tone.
        for k in (0, 3, 6, 8, 12):
            for j, p in enumerate((root, "G3", color)):
                play(None, k/4+j*.016, p, .41, 98-j*4, .84, -.72+j*.7,
                     part="guitars", articulation="picking", release=.057)
        bass_steps = (0, 2, 3, 4, 6, 7)
    elif hook or solo:
        # The left hand drives eighths. The right side anticipates beats
        # and holds through them, with independent chord releases.
        accents = (0, 3, 6) if i%2 == 0 else (0, 2, 5)
        for k in range(int(2*end)):
            strong = k in accents
            play(None, .5*k, root, .462 if strong else .365, 108 if strong else 85, .94, -.96,
                 part="guitars", articulation="power_chord", direction="down",
                 strum_ms=8+k%3, include_octave=strong, release=.044)
        right = ((0,1.5,3), (0,2.5), (0,.75,2.5), (0,2,3.5))[i%4]
        for n, t in enumerate(right):
            if t >= end:
                break
            until = min(end, right[n+1] if n+1 < len(right) else 4)
            _power(play, t+.027, root, until-t-.09, 97-3*n, .97, gain=.88)
        if section == "return" or i in (2,5):
            play(None, .05, color, end-.19, 79, .45, .69, part="guitars", articulation="picking")
        bass_steps = tuple(range(int(end*2)))
    else:
        # Chokes in the verse, open answers in the intro and interlude.
        steps = (0,3,6,10,14) if half else (0,2,5,6,8,11,14) if section.startswith("verse") else (
            (0,6,10,14) if pre else ((0,3,7,10,13) if i%2==0 else (0,2,6,8,11)))
        for n, step in enumerate(steps):
            t = step/4
            if t >= end:
                break
            mute = half and not pre or section.startswith("verse") and n%3 != 0
            length = min(end-t, ((steps[n+1]-step)/4 if n+1 < len(steps) else 4-t))
            _power(play, t, root, min(.3 if mute else 1.26, length-.05),
                   83 if mute else 103, -.72, mute=mute)
        if not half or pre:
            _power(play, .034, root, end-.14 if pre else 1.34, 90, .86, gain=.75)
            play(None, 1.54, color, end-1.73, 81, .33, .77, part="guitars", articulation="picking")
        bass_steps = (0,3,4,7) if half else (0,1,3,4,5,7)
    for k in bass_steps:
        if k/2 < end:
            p = shifted(bass, 12) if k == 7 and i%2 and not hook and key(bass) <= 36 else bass
            play("pick_bass", k/2, p, .43 if not half else .49, 106 if k%4==0 else 90, 1.58, release=.046)
    kicks = (0,1.5,2.75) if half else (0,.5,1.5,2.5,3.5) if i%2 else (0,1.5,2,3.25)
    for t in kicks:
        if t < end and (not fill or t < 2):
            hit(play, "kick", t, 111 if not t else 99, 1.76)
    for t in ((2,) if half else (1,3)):
        if t < end and (not fill or t < 1.75):
            hit(play, "snare", t+.012, 113, 1.25, .67)
    for k in range(4 if fill else int(end*2)):
        if half and k%2:
            continue
        crash = k==0 and (hook and i in (0,4) or not i and not half)
        cymbal = "crash" if crash else "ride" if hook else "open_hat" if k==7 else "closed_hat"
        hit(play, cymbal, k/2, 98 if crash else 59 if k%2 else 80,
            .79 if crash else .48, 2.21 if crash else .52, .33 if hook else -.27)


# Britrock · Red Shift. The bass is the opening voice. The upper guitar
# interrupts it, then holds a high E while the bass turns through D sharp.
_BR_HOOK = (
    ("A", "C#5 E5 - C#5", (2,9,3,2), {0:"slide"}),
    ("B/D#", "E5 D#5 B4 -", (4,7,2,3), {0:"pull_off"}),
    ("F#m", "- A4 G#4 F#4 C#5", (2,2,1,3,8), {1:"pull_off",3:"bend"}),
    ("C#7/G#", "B4 G#4 F4 -", (6,2,5,3), {0:"slide"}),
)
BRITROCK = {
    "riff": (
        ("F#m", "-", (16,)), ("F#m", "- C#4 C4 C#4", (10,2,1,3), {1:"hammer_on"}),
        ("A", "-", (16,)), ("C#7", "- G#4 F4 -", (5,4,4,3), {0:"slide"}),
    ),
    "verse": (
        ("F#m", "- F#3 C#4 -", (6,3,4,3)), ("G#m", "B3 - B3 E4", (7,5,2,2)),
        ("D#dim", "D#4 F#4 -", (5,4,7)), ("D", "-", (16,)),
        ("Bm", "- D4 C#4 B3", (3,3,2,8)), ("G", "- B3 D4 G4", (6,2,3,5)),
        ("C#7", "G#4 F4 G#4 -", (2,4,6,4)), ("C#7", "-", (16,)),
    ),
    "chorus": _BR_HOOK + (
        ("Dmaj7", "F#4 A4 C#5 -", (3,3,6,4)),
        ("E", "B4 G#4 B4 E5", (3,2,3,8), {2:"slide"}),
        ("G", "D5 B4 G4", (6,6,4)), ("C#7", "G#4 -", (10,6), {0:"half"}),
    ),
    "break": (
        ("D", "-", (16,)), ("Bb", "- F4 E4", (8,6,2)),
        ("A/C#", "E4 C#4 -", (8,4,4)), ("C", "-", (16,)),
    ),
    "build": (
        ("Bm", "F#4 B4 F#4", (3,5,8)), ("G#dim", "F4 D4 B3 D4", (3,3,2,8)),
        ("C#sus", "C#4 G#4 F#4", (3,3,10)), ("C#7", "F4 -", (5,11)),
    ),
    "return": _BR_HOOK + (
        ("Bm", "F#4 A4 C#5 E5", (3,3,6,4), {2:"hammer_on"}),
        ("Dmaj7", "D5 F#5 -", (3,10,3), {1:"relax"}),
        ("C#7", "F5 D#5 C#5 G#4", (4,2,6,4), {0:"pull_off"}),
        ("F#m", "A4 G#4 F#4 -", (3,1,8,4)),
    ),
    "turn": (
        ("F#m", "-", (16,)), ("A", "- E4 F#4 A4", (8,3,2,3)),
        ("D#dim", "A4 F#4 D#4 -", (4,2,6,4)), ("C#7", "-", (16,)),
    ),
}
_FS = {
    "G#m":"G#1 G#2 B3 D#4", "Bb":"Bb1 Bb2 D4 F4",
    "F#m":"F#1 F#2 A3 C#4", "D#dim":"D#2 D#3 F#3 A3", "C#7":"C#2 C#3 F3 B3",
    "E":"E1 E2 G#3 B3", "D":"D2 D3 F#3 A3", "Bm":"B1 B2 D3 F#3", "G":"G1 G2 B3 D4",
    "A":"A1 A2 C#4 E4", "B/D#":"D#2 B2 D#4 F#4", "C#7/G#":"G#1 C#3 F3 B3",
    "Dmaj7":"D2 D3 F#3 C#4", "A/C#":"C#2 A2 C#4 E4",
    "C":"C2 C3 E3 G3", "G#dim":"G#1 G#2 B3 D4", "C#sus":"C#2 C#3 F#3 G#3",
}
# Sixteenth, interval above the bass, gate, and who plays it. The gap
# after the octave leap is filled by two stabs from the guitar alone.
_LOW = (
    ((0,0,3,"both"), (3,12,2,"bass"), (5,7,1,"guitar"), (7,0,2,"guitar"),
     (9,0,1,"bass"), (10,3,2,"bass"), (13,2,1,"guitar"), (14,0,2,"both")),
    ((0,0,2,"bass"), (2,0,1,"guitar"), (4,7,3,"both"), (8,0,1,"bass"),
     (9,12,2,"guitar"), (11,7,2,"bass"), (14,1,1,"guitar"), (15,0,1,"bass")),
)


def britrock(play, section, i, size, row, tempo):
    chord = row[0]
    bass, root, third, top = _FS[chord].split()
    big = section in ("chorus", "return")
    quiet = section in ("break", "pickup")
    build = section == "build"
    last = i == size-1
    if section == "return" and i == 0:
        # Same C#–E–C# contour as the opening slide, on one bent string.
        guitar(play, tempo, 0, "E5", 2.67, 103, bend=3, release_at=1.9, gain=.84, pan=.06)
        guitar(play, tempo, 3.5, "C#5", .42, 88, gain=.84, pan=.06)
    else:
        _lead(play, row, tempo, 91 if big else 76, lift=.08, pan=.06,
              gain=.84 if big else .44, expressive=False)

    def low(at, p, length, velocity):
        play(None, at, p, length, velocity, 1.48, part="riff", release=.053)

    if quiet or build:
        low(0, bass, 1.73 if build else 3.2, 95)
        for k, p in enumerate((third,top)):
            play("piano", .023*k, p, 1.56 if build else 3.76, 83, .92, .31)
        if quiet:
            hit(play, "kick", 0, 96, 1.54)
            hit(play, "low_tom", 2.5 if i%2 else 2, 87, .93)
            return
        # Climb from triplet quarter notes to eighths. One beat of silence.
        end = 3 if last else 4
        for step in range(3*end):
            if i<2 and step%2:
                continue
            t = step/3
            hit(play, "snare", t, 65+9*i+step, .91)
            if step%3 == 0:
                hit(play, "kick", t, 103, 1.55)
                _power(play, t, root, .47, 93, -.62, mute=True)
        return

    if big:
        # Bass and guitar stop trading places for the chorus.
        times = (0,.75,1.5,2.5,3) if i%2==0 else (0,1,1.75,2,3.5)
        for n, t in enumerate(times):
            dur = (times[n+1] if n+1<len(times) else 4)-t
            low(t, bass, dur-.057, 112 if n==0 else 101)
            _power(play, t, root, dur-.067, 107 if n==0 else 95, -.86, gain=.91)
        for t in (0,2):
            _power(play, t+.023, root, 1.78, 94, .89, gain=.75)
        for t, p in ((.021,third),(2.031,top)):
            play(None, t, p, 1.68, 81, .51, .69, part="guitars", articulation="picking")
        kicks = times[::2]
    else:
        end = 8 if last and section in ("turn","verse") else 16
        for step, delta, gate, who in _LOW[i%2]:
            if step >= end:
                continue
            if chord == "D#dim" and delta == 7:
                delta = 6
            if delta == 3 and chord in ("A","E","D","G","C#7"):
                delta = 4
            if who != "guitar":
                offset = delta-12 if key(bass)+delta > 48 else delta
                low(step/4, shifted(bass, offset), gate/4-.042, 110 if who=="both" else 95)
            if who != "bass":
                pitch = shifted(bass, 12+delta)
                if who == "both" and not chord.endswith("dim"):
                    _power(play, step/4+.012, pitch, gate/4-.054, 102, -.49)
                elif step in (2, 5, 13, 14):
                    # The heel of the hand stays down for the short answers.
                    if step in (2, 5):
                        play(None, step/4-.198, "A2", .102, 72, .51, -.26,
                             part="guitars", articulation="ghost_note", release=.033)
                    _power(play, step/4+.012, pitch, gate/4-.056, 99, .23, mute=True, gain=1.12)
                else:
                    play(None, step/4+.012, pitch, gate/4-.056, 88, .9, .34,
                         part="guitars", articulation="picking", release=.059, attack=.0018)
        kicks = (0,2,2.75) if i%2 else (0,.75,2.25,3.5)
        if end == 8:
            hit(play, "snare", 1, 107, 1.16)
            hit(play, "kick", 0, 112, 1.66)
            if section == "verse":
                hit(play, "pedal_hat", 3.5, 68, .48)
            return

    for t in kicks:
        hit(play, "kick", t, 108, 1.68)
    for t in (1,3):
        hit(play, "snare", t+.023, 111 if big else 96, 1.19, .59)
    for n in range(8):
        if not n and big and i%4==0:
            hit(play, "crash", 0, 96, .81, 2.6, .3)
        elif big or n%2 or section == "riff":
            hat = "open_hat" if n==7 and i%2 else "loose_hat" if big else "closed_hat"
            hit(play, hat, n/2+.015*(n%2), 75 if n%2 else 53, .52, .46, -.3)
    if last and big:
        hit(play, "low_tom", 2.75 if section=="return" else 3.5, 105, 1.2)
