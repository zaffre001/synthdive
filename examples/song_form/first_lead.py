"""Fingering and phrasing of the two rock top lines, over the original band."""
from synthdive.engine import number
from synthdive.forms import measures
from .first_band import plan
from synthdive.frets import GUITAR
from synthdive.parts import key


def perform(score, name):
    """Play the already voiced melody. Keep the band's seed and piano doubling."""
    bars = score["length"] // 4
    bpm = number(score, "bpm", 30, 300)
    by_bar = [[] for _ in range(bars)]
    for event in score["events"]:
        by_bar[int(event["at"]//4)].append(event)
    japan = name == "jrock"
    events = []
    for start, section, i, size in measures(plan(name)):
        bar = by_bar[start//4]
        # Leave the arpeggiated backing under the piano alone.
        if section in ("middle", "turn", "pickup"):
            events.extend(bar)
            continue
        if japan and section == "pre" and size == 4:
            i += 4
        events.extend(e for e in bar if e.get("part") != "lead")
        notes = [e for e in bar if e.get("part") == "lead"]
        events.extend(_phrase(notes, bpm, japan, section, i%8))
    score["events"] = events


def _phrase(notes, bpm, japan, section, i):
    """Read a bar left to right. Each call to pick starts one string attack."""
    unit = 60 / bpm
    line = iter(notes)
    played = []

    def pick(string, *links, slide_in=0, vibrato=0, bend=0, release=False,
             late=0, lift=0, accent=0, rake=False):
        e = next(line)
        base = GUITAR[string-1]
        fret = key(e.pop("pitch"))-base
        end = e["at"]+e["duration"]
        at = e["at"] = round(e["at"]+late, 5)
        if rake:
            # Brush the muted neighbours just ahead of a strong bend.
            for pitch, advance, velocity in (("G3", .048, 48), ("B3", .025, 63)):
                played.append(dict(part="lead", articulation="ghost_note", pitch=pitch,
                                   at=round(at-advance/unit, 5), duration=.034, release=.015,
                                   velocity=velocity, gain=.35, pan=e["pan"]))
        played.append(e)
        e.update(string=string, fret=fret, release=.095)
        e["velocity"] += accent
        if e["velocity"] < 91:
            e["attack"] = round(.003+(91-e["velocity"])*.00035, 5)
        if vibrato:
            e["vibrato_cents"] = vibrato
        if bend:
            # The written pitch is normally the destination. In a D–E–D
            # turn, start on the written D and let one bend play all three.
            e.update(articulation="bend", bend_semitones=bend)
            if release:
                back = next(line)
                if key(back["pitch"]) == base+fret+bend:
                    back = next(line)
                else:
                    e["fret"] -= bend
                assert key(back["pitch"]) == base+e["fret"]
                end = back["at"]+back["duration"]
                # Keep the recorded rise intact even at the fastest tempo.
                e["bend_release_at"] = round(max(.30/unit, back["at"]-at-.16), 5)
            else:
                e["fret"] -= bend
            if vibrato:
                e.update(vibrato_hz=5.9 if japan else 5.15, vibrato_delay_ms=305 if japan else 337)
        moves = []
        if slide_in:
            e["fret"] -= slide_in
            moves.append(dict(technique="slide", at=.075, fret=fret,
                              slide_ms=round(min(103, (155 if japan else 209)*unit), 2)))
        for technique in links:
            target = next(line)
            end = target["at"]+target["duration"]
            destination = key(target["pitch"])-base
            when = target["at"]-at
            move = dict(technique=technique, fret=destination)
            if technique == "slide":
                # Start moving ahead of the beat so the finger lands in time.
                ms = min(136, (104+25*abs(destination-fret))*unit)
                when -= .001*ms/unit
                move["slide_ms"] = round(ms, 2)
            move["at"] = round(when, 5)
            moves.append(move)
            fret = destination
        if moves:
            e["moves"] = moves
        e["duration"] = round(end-at-lift, 5)

    player = _jrock if japan else _britrock
    player(pick, section, i)
    assert next(line, None) is None
    return played


def _britrock(pick, section, i):
    """Leave space after the descending phrases and linger on the refrain."""
    if section == "verse":
        if i in (0, 4):
            pick(2, "pull_off", slide_in=2 if not i else 0, late=.025, accent=-4)
            pick(2, vibrato=26, late=.03, lift=.24)
        elif i in (1, 7):
            pick(2, vibrato=22, late=.035, lift=.22)
            pick(2, slide_in=2 if i == 1 else 0, lift=.15)
        elif i in (2, 6):
            pick(2, "slide" if i == 2 else "pull_off", late=.02)
            pick(2, "pull_off", lift=.19, accent=-5)
        elif i == 3:
            pick(3, "slide", vibrato=21, late=.03, lift=.31)
        else:
            pick(2, vibrato=25, lift=.32)
            pick(1, bend=2, vibrato=28, accent=7)
    elif section == "pre":
        if i < 2:
            pick(2, lift=.15)
            pick(1, "pull_off", accent=5)
            pick(1, vibrato=26, late=.024)
        else:
            pick(1, accent=5)
            pick(1, "slide", lift=.19)
    elif i == 0:
        # B over G, then D–E–D without re-picking the high point.
        pick(2, slide_in=2 if section == "chorus" else 3, vibrato=30, accent=7, lift=.16)
        pick(2, bend=2, release=True, vibrato=39, accent=13, lift=.12, rake=True)
    elif i == 1:
        pick(2, "pull_off", late=.024)
        pick(2, vibrato=31, late=.04, lift=.29)
    elif i == 2:
        pick(1, "pull_off", "slide", vibrato=25, accent=4, lift=.14)
    elif i in (3, 7):
        if i == 7 and section == "chorus":
            pick(2, vibrato=24, lift=.34)
            pick(2, slide_in=2, lift=.21)
        elif i == 7:
            pick(2, "slide", vibrato=24, late=.022, lift=.24)
        else:
            pick(2, bend=2 if section == "chorus" else 1, vibrato=41, accent=7, lift=.15)
            pick(2, vibrato=22, late=.035, lift=.18)
    elif i == 4:
        pick(2, "slide", accent=4)
        pick(1, "hammer_on", vibrato=30, late=.015)
    elif i == 5:
        pick(1, "pull_off", late=.02)
        pick(1, vibrato=31, lift=.18)
    elif section == "return":
        # Expose the borrowed E-flat before sliding back to C.
        pick(1, "pull_off", "slide", vibrato=33, accent=6, lift=.13)
    else:
        pick(2, "pull_off", lift=.09)
        pick(2, "slide", late=.02, lift=.23)


def _jrock(pick, section, i):
    """Short ornaments inside the beat, with a clear attack at each arrival."""
    if section == "verse":
        if i in (0, 4):
            pick(2, slide_in=2 if not i else 0, late=.012, lift=.19)
            pick(2, "hammer_on", "pull_off" if not i else "slide", vibrato=25)
        elif i in (1, 5):
            pick(3 if i == 1 else 2, "pull_off" if i == 1 else "hammer_on", accent=-3)
            pick(3 if i == 1 else 2, vibrato=24, lift=.23)
        elif i == 2:
            pick(3, "slide", late=.014)
            pick(2, "hammer_on", accent=5, lift=.17)
        elif i == 6:
            pick(2, "pull_off", lift=.13)
            pick(2, vibrato=23, lift=.12)
        else:
            pick(2 if i == 3 else 3, bend=2 if i == 3 else 0, vibrato=31, lift=.22)
            pick(2 if i == 3 else 3, late=.019, lift=.18)
    elif section == "pre":
        if i == 2:
            pick(3, "slide")
            pick(2, vibrato=24, lift=.22)
        elif i < 4:
            pick(3, vibrato=23, lift=.2)
            pick(2 if i < 2 else 3, late=.02, accent=-4)
        elif i < 6:
            pick(2, "slide", accent=4)
            pick(1, "pull_off", lift=.11)
        elif i == 6:
            pick(2, "hammer_on")
            pick(1, "hammer_on", accent=5)
        else:
            pick(1, "pull_off", accent=9)
            pick(1, lift=.24)
    elif i == 0:
        # Let the first D speak. B–A–B fits under one pick before the leap.
        pick(2, slide_in=2 if section == "chorus" else 0, accent=8)
        pick(2, "pull_off", "hammer_on", late=.012, lift=.13)
        pick(1, bend=2 if section == "chorus" else 0, vibrato=40, accent=12, rake=section == "chorus")
    elif i == 1:
        pick(1, "pull_off", "slide", vibrato=29, lift=.18)
    elif i == 2:
        # A becomes A-sharp on F#7 in the reprise. Keep that attack exposed.
        pick(2, "slide", accent=5, lift=.06)
        pick(1, "hammer_on", vibrato=27, accent=6)
    elif i == 3:
        pick(1, bend=1, vibrato=43, accent=11, late=.024, lift=.22)
        pick(2, late=.021, lift=.2)
    elif i == 4:
        pick(2, "slide", accent=5)
        pick(2 if section == "chorus" else 1, "hammer_on", lift=.07)
        pick(1, vibrato=32, accent=10)
    elif i == 5 and section == "return":
        pick(1, "pull_off", slide_in=2, accent=10)
        pick(1, "slide", vibrato=29, lift=.22)
    elif i == 5:
        pick(2, vibrato=31, lift=.29)
        pick(2, lift=.22)
    elif i == 6 and section == "chorus":
        pick(2, "hammer_on", accent=4)
        pick(1, "slide", vibrato=28, lift=.09)
    elif i == 6:
        # E resolves to D over the tonic without a second attack.
        pick(1, bend=2, release=True, vibrato=22, accent=7)
        pick(2, vibrato=27, lift=.28)
    elif section == "return":
        pick(2, vibrato=36, lift=.19)
        pick(3, vibrato=18, lift=.32)
    else:
        pick(1, "pull_off", accent=6)
        pick(1, vibrato=28, lift=.23)
