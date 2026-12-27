"""Write a score as LilyPond notation, and as a PDF where LilyPond is installed.

The mixer needs no metre or key, so they come from the score's optional
"notation" object or from the caller. Onsets and lengths are rounded to a grid
of binary note values. Tuplets, grace notes, glides and fret moves are not written.
"""
from fractions import Fraction
import math
import re
import shutil
import subprocess
from pathlib import Path

from .engine import fields
from .frets import TUNING
from .parts import expand

LILYPOND = "2.24.0"
# Family, voice, printed name, short name, clef. A grand staff splits at middle C,
# "auto" takes treble or bass from the notes, and no clef means no pitch.
ORCHESTRA = (
    ("wind", "piccolo", "Piccolo", "Picc.", "treble"),
    ("wind", "flute", "Flute", "Fl.", "treble"),
    ("wind", "oboe", "Oboe", "Ob.", "treble"),
    ("wind", "clarinet", "Clarinet", "Cl.", "treble"),
    ("wind", "bassoon", "Bassoon", "Bsn.", "bass"),
    ("wind", "tenor_sax", "Tenor Saxophone", "T. Sax.", "treble"),
    ("brass", "horn", "Horn", "Hn.", "auto"),
    ("brass", "muted_horn", "Horn, muted", "Hn. sord.", "auto"),
    ("brass", "trumpet", "Trumpet", "Tpt.", "treble"),
    ("brass", "muted_trumpet", "Trumpet, muted", "Tpt. sord.", "treble"),
    ("brass", "trombone", "Trombone", "Tbn.", "bass"),
    ("brass", "tuba", "Tuba", "Tba.", "bass"),
    ("percussion", "timpani", "Timpani", "Timp.", "bass"),
    ("percussion", "glockenspiel", "Glockenspiel", "Glock.", "treble"),
    ("percussion", "xylophone", "Xylophone", "Xyl.", "treble"),
    ("percussion", "vibraphone", "Vibraphone", "Vib.", "treble"),
    ("percussion", "tubular_bells", "Tubular Bells", "T. B.", "treble"),
    ("percussion", "marimba", "Marimba", "Mar.", "grand"),
    ("percussion", "orchestral_triangle", "Triangle", "Tri.", None),
    ("percussion", "tambourine", "Tambourine", "Tamb.", None),
    ("percussion", "orchestral_cymbal", "Cymbals", "Cym.", None),
    ("percussion", "concert_bass_drum", "Bass Drum", "B. D.", None),
    ("keys", "harp", "Harp", "Hp.", "grand"),
    ("keys", "piano", "Piano", "Pno.", "grand"),
    ("keys", "upright_piano", "Upright Piano", "Pno.", "grand"),
    ("keys", "player_piano", "Player Piano", "Pno.", "grand"),
    ("keys", "yamaha_upright", "Upright Piano", "Pno.", "grand"),
    ("keys", "pipe_organ", "Organ", "Org.", "grand"),
    ("keys", "acoustic_guitar", "Guitar", "Gtr.", "treble_8"),
    ("keys", "electric_guitar", "Electric Guitar", "E. Gtr.", "treble_8"),
    ("keys", "finger_bass", "Bass Guitar", "Bass", "bass_8"),
    ("keys", "pick_bass", "Bass Guitar, pick", "Bass", "bass_8"),
    ("choir", "choir_soprano", "Soprano", "S.", "treble"),
    ("choir", "choir_alto", "Alto", "A.", "treble"),
    ("choir", "choir_tenor", "Tenor", "T.", "treble_8"),
    ("choir", "choir_bass", "Bass", "B.", "bass"),
    ("strings", "solo_violin", "Solo Violin", "Vn. solo", "treble"),
    ("strings", "violin_section", "Violins", "Vn.", "treble"),
    ("strings", "viola_section", "Violas", "Va.", "alto"),
    ("strings", "cello_section", "Cellos", "Vc.", "bass"),
    ("strings", "solo_contrabass", "Contrabass", "Cb.", "bass_8"),
    ("strings", "strings", "Strings", "Str.", "grand"),
    ("strings", "pizzicato", "Strings, pizzicato", "Str. pizz.", "grand"),
    ("strings", "spiccato", "Strings, spiccato", "Str. spicc.", "grand"),
)
KNOWN = {row[1]: row for row in ORCHESTRA}
FAMILIES = ("wind", "brass", "percussion", "keys", "choir", "strings", "other")
BOWED = ("solo_violin", "violin_section", "viola_section", "cello_section", "solo_contrabass", "strings")
# These ring on after the stroke. A later note may cut a written length short.
RINGING = ("harp", "piano", "upright_piano", "player_piano", "yamaha_upright", "marimba", "glockenspiel",
           "xylophone", "vibraphone", "tubular_bells", "acoustic_guitar", "electric_guitar")
SILENT = ("choir_breath",)
# The mixer ignores a pitch on these, and plays A4 on the plain synth voices that lack one.
UNPITCHED = ("drums", "kick", "hat", "snare", "noise", "foley")
SYNTHS = ("sine", "triangle", "bell", "pluck", "pad", "bass")
SHORT = {"spiccato", "staccato", "pizzicato", "hit", "damped", "mute", "muted", "dead_stroke", "ghost_note",
         "palm_mute", "slap", "pop", "side_hit", "short_clash", "stick", "harmonic"}
DOTTED = {"spiccato", "staccato"}
TREMOLO = {"tremolo", "roll", "fast_roll", "crescendo", "flutter_tonguing", "tremolo_picking"}
DYNAMICS = ((49, "pp"), (64, "p"), (79, "mp"), (94, "mf"), (109, "f"), (127, "ff"))
STEPS = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
SHARPS = ("c", "cis", "d", "dis", "e", "f", "fis", "g", "gis", "a", "ais", "b")
FLATS = ("c", "des", "d", "ees", "e", "f", "ges", "g", "aes", "a", "bes", "b")
# Plain and dotted values from a breve to a sixty-fourth, in quarter notes.
PLAIN = [Fraction(8, 2**k) for k in range(8)]
SINGLE = sorted(PLAIN+[d*Fraction(3, 2) for d in PLAIN], reverse=True)


def quote(text):
    return '"'+str(text).replace("\\", "\\\\").replace('"', '\\"')+'"'


def bar_list(value, name, convert):
    """One value for the whole piece, or [bar, value] pairs with bars counted from one."""
    pairs = value if isinstance(value, list) else [[1, value]]
    out = []
    for pair in pairs:
        if not isinstance(pair, (list, tuple)) or len(pair) != 2 or type(pair[0]) is not int or pair[0] < 1:
            raise ValueError(f"notation.{name} must be one value or [bar, value] pairs with bars from 1")
        out.append((pair[0]-1, convert(pair[1])))
    out.sort(key=lambda pair: pair[0])
    if not out or out[0][0] != 0 or len({bar for bar, _ in out}) != len(out):
        raise ValueError(f"notation.{name} must start at bar 1 and name each bar once")
    return out


def key_signature(text):
    match = re.fullmatch(r"([A-G])([#b]?)(m?)", text) if isinstance(text, str) else None
    if not match:
        raise ValueError("notation.key must look like C, F#m or Bb")
    letter, accidental, minor = match.groups()
    tonic = (STEPS[letter]+{"": 0, "#": 1, "b": -1}[accidental]) % 12
    # Position on the circle of fifths decides how other pitches are spelled.
    fifths = (tonic+(3 if minor else 0))*7 % 12
    if fifths > 6 or (fifths == 6 and accidental == "b"):
        fifths -= 12
    name = letter.lower()+{"": "", "#": "is", "b": "es"}[accidental]
    return name+(" \\minor" if minor else " \\major"), fifths < 0 or (fifths == 0 and accidental == "b")


def settings(project, options):
    spec = project.get("notation", {})
    try:
        fields(spec, "title subtitle composer time key tempo offset grid marks voices")
    except ValueError as exc:
        raise ValueError(f"notation: {exc}") from exc
    spec = {**spec, **{k: v for k, v in options.items() if v is not None}}
    loop = project.get("kind") == "bgm"
    match = re.fullmatch(r"(\d{1,2})/(1|2|4|8|16)", str(spec.get("time", "4/4")))
    if not match or not 0 < int(match[1]) <= 32:
        raise ValueError("notation.time must look like 4/4 or 6/8")
    beats, unit = int(match[1]), int(match[2])
    bar = Fraction(4*beats, unit)
    compound = unit >= 8 and beats % 3 == 0 and beats > 3
    grid = Fraction(spec.get("grid", .25)).limit_denominator(64)
    if grid not in (1, Fraction(1, 2), Fraction(1, 4), Fraction(1, 8)):
        raise ValueError("notation.grid must be 1, 0.5, 0.25 or 0.125 quarter notes")
    if loop and "tempo" in spec:
        raise ValueError("notation.tempo only applies to sfx. A bgm score is timed by bpm")

    def bpm(value):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not 20 <= value <= 400:
            raise ValueError("notation.tempo must be 20 to 400 quarter notes per minute")
        return value

    offset = spec.get("offset", 0)
    if isinstance(offset, bool) or not isinstance(offset, (int, float)) or offset < 0:
        raise ValueError("notation.offset must be zero or more")
    marks = spec.get("marks", [])
    voices = spec.get("voices")
    if voices is not None and (not isinstance(voices, list) or not all(isinstance(v, str) for v in voices)):
        raise ValueError("notation.voices must be a list of voice names")
    return dict(
        title=spec.get("title"), subtitle=spec.get("subtitle"), composer=spec.get("composer"),
        time=f"{beats}/{unit}", bar=bar, pulse=Fraction(4*(3 if compound else 1), unit), grid=grid,
        keys=bar_list(spec.get("key", "C"), "key", key_signature),
        tempo=bar_list(project["bpm"] if loop else spec.get("tempo", 60), "tempo", bpm),
        offset=offset, seconds=not loop, voices=voices,
        marks=bar_list(marks, "marks", str) if marks else [])


def to_beats(t, s):
    """Quarter notes from the first barline to a time in the score's own unit."""
    t -= s["offset"]
    if not s["seconds"]:
        return t
    beat = 0
    for i, (bar, bpm) in enumerate(s["tempo"]):
        span = None if i+1 == len(s["tempo"]) else (s["tempo"][i+1][0]-bar)*float(s["bar"])
        if span is None or t < span*60/bpm:
            return beat+t*bpm/60
        t -= span*60/bpm
        beat += span


def midi_of(pitch):
    if isinstance(pitch, str):
        match = re.fullmatch(r"([A-G])([#b]?)([0-8])", pitch)
        if not match:
            raise ValueError(f"Invalid note: {pitch}")
        return 12*(int(match[3])+1)+STEPS[match[1]]+{"": 0, "#": 1, "b": -1}[match[2]]
    if isinstance(pitch, bool) or not isinstance(pitch, (int, float)) or pitch <= 0:
        raise ValueError(f"Invalid pitch: {pitch}")
    return round(69+12*math.log2(pitch/440))


def spell(pitch, flat):
    """A LilyPond pitch. Written note names keep their own accidental."""
    midi = midi_of(pitch)
    if isinstance(pitch, str):
        name = pitch[0].lower()+{"#": "is", "b": "es"}.get(pitch[1:-1], "")
        # Cb and B# belong to the neighbouring octave by number but not by letter.
        octave = int(pitch[-1])
    else:
        name = (FLATS if flat else SHARPS)[midi % 12]
        octave = midi//12-1
    return name+("'"*(octave-3) if octave > 3 else ","*(3-octave))


def value(d):
    """The LilyPond name of a plain or dotted note value."""
    for dots, plain in (("", d), (".", d*Fraction(2, 3))):
        ratio = Fraction(4)/plain
        if plain == 8:
            return "\\breve"+dots
        if ratio.denominator == 1 and ratio.numerator & (ratio.numerator-1) == 0:
            return str(ratio.numerator)+dots
    raise ValueError(f"No single note value lasts {d} quarter notes")


def split(pos, length, pulse):
    """Note values that fill a length from a place in the bar and keep each pulse visible."""
    compound = pulse.numerator % 3 == 0
    out = []
    while length > 0:
        off = pos % pulse
        if off:
            fits = [d for d in SINGLE if d <= min(length, pulse-off)]
        elif length in SINGLE and (not compound or length <= pulse or length % pulse == 0):
            fits = [length]
        else:
            fits = ([d for d in SINGLE if d <= length and d % pulse == 0]
                    or [d for d in SINGLE if d <= min(length, pulse)])
        d = max(fits)
        out.append(d)
        pos += d
        length -= d
    return out


def rests(pos, length, pulse):
    """Rest values that fill a length. Each starts on a multiple of its own value."""
    compound = pulse.numerator % 3 == 0
    out = []
    while length > 0:
        off = pos % pulse
        if compound and not off:
            fits = [d for d in SINGLE if d <= length and not d % pulse] or [d for d in PLAIN if d <= length]
        else:
            room = min(length, pulse-off) if off else length
            fits = [d for d in PLAIN if d <= room and not (off if compound else pos) % d]
        d = max(fits)
        out.append(d)
        pos += d
        length -= d
    return out


def shorten(name):
    return name if len(name) <= 5 else name[:4].rstrip()+"."


def instrument(event):
    """Staff key, family, name, short name and clef for an event, and whether it is pitched.

    The last is None for a voice the table does not know. Its events decide one by one.
    """
    voice = event["voice"]
    match = re.fullmatch(r"(choir_(?:bass|tenor|alto|soprano))_(?:pp|messa|forte)", voice)
    if match:
        voice = match[1]
    if voice in KNOWN:
        family, _, name, short, clef = KNOWN[voice]
        return voice, family, name, short, clef, clef is not None
    if voice == "drums":
        piece = str(event.get("piece", "kit"))
        name = piece.replace("_", " ").capitalize()
        return "drums:"+piece, "percussion", name, shorten(name), None, False
    name = voice.replace("_", " ").capitalize()
    if voice in UNPITCHED:
        return voice, "percussion", name, shorten(name), None, False
    return voice, "other", name, shorten(name), None, True if voice in SYNTHS else None


def notes_of(project, s):
    """Quantized notes by staff key, with what was left out along the way."""
    events = expand(project)[0].get("events")
    if not isinstance(events, list) or not events:
        raise ValueError("Expected events to engrave")
    staves, stats = {}, dict(notes=0, skipped=0, shift=0.0)
    for index, e in enumerate(events):
        try:
            if not isinstance(e, dict) or not isinstance(e.get("voice"), str):
                raise ValueError("Expected an event with a voice")
            key, family, name, short, clef, pitched = instrument(e)
            if e["voice"] in SILENT or (s["voices"] is not None and key not in s["voices"]
                                        and e["voice"] not in s["voices"]):
                stats["skipped"] += 1
                continue
            at = e.get("at", 0)
            start = to_beats(at, s)
            onset = max(Fraction(0), round(start/float(s["grid"]))*s["grid"])
            length = s["grid"]
            if "duration" in e:
                # Round the length, not the end. A note played early keeps its written value.
                length = max(s["grid"], round((to_beats(at+e["duration"], s)-start)/float(s["grid"]))*s["grid"])
            flat = [f for b, (_, f) in s["keys"] if b <= onset//s["bar"]][-1]
            if "pitches" in e:
                pitches = list(e["pitches"])
            elif "pitch" in e:
                pitches = [e["pitch"]]
            elif e["voice"] in TUNING and type(e.get("string")) is int and type(e.get("fret")) is int:
                pitches = [440*2**((TUNING[e["voice"]][e["string"]-1]+e["fret"]-69)/12)]
            else:
                pitches = []
            style = e.get("articulation", e["voice"] if e["voice"] in ("pizzicato", "spiccato") else None)
            sung = family == "choir" or e["voice"] in ("vocal_chop", "choir", "synth_vocal_chop", "synth_choir")
            if pitched is False:
                pitches = []
            elif not pitches and e["voice"] in SYNTHS:
                pitches = [440]
            elif not pitches and pitched:
                # A glissando or noise on a pitched instrument has no notes to write.
                stats["skipped"] += 1
                continue
            elif not pitches:
                # Struck or shaken. It gets a line of its own with the percussion.
                key, family = key+":unpitched", "percussion"
            staff = staves.setdefault(key, dict(key=key, family=family, name=name, short=short, clef=clef,
                                                pitched=bool(pitches), sung=sung, notes=[]))
            staff["pitched"] = staff["pitched"] or bool(pitches)
            staff["notes"].append(dict(
                start=onset, length=length, style=style, velocity=e.get("velocity"),
                pitches={midi_of(p): spell(p, flat) for p in pitches},
                short="duration" not in e or style in SHORT or not pitches,
                syllable=style or "a" if sung else None))
            stats["notes"] += 1
            stats["shift"] += abs(float(onset)-start)
        except (ValueError, TypeError, KeyError, IndexError) as exc:
            raise ValueError(f"events[{index}]: {exc}") from exc
    if not staves:
        raise ValueError("No events left to engrave")
    return staves, stats


def chords_of(notes):
    """Notes that start and end together become one chord."""
    merged = {}
    for n in sorted(notes, key=lambda n: (n["start"], -max(n["pitches"], default=0))):
        chord = merged.setdefault((n["start"], n["length"], n["style"]), dict(n, pitches={}))
        chord["pitches"].update(n["pitches"])
    return sorted(merged.values(), key=lambda c: (c["start"], -max(c["pitches"], default=0)))


def layers_of(chords, ringing, limit):
    """Pack chords into lines where nothing overlaps. Returns the lines and the notes cut short."""
    layers, cut = [], 0
    for chord in chords:
        free = [layer for layer in layers if layer[-1]["start"]+layer[-1]["length"] <= chord["start"]]
        if free:
            free[0].append(chord)
        elif len(layers) < limit:
            layers.append([chord])
        elif ringing:
            # The string or bar keeps sounding. Write the earlier note up to this one.
            layer = min(layers, key=lambda layer: layer[-1]["start"]+layer[-1]["length"])
            if layer[-1]["start"] == chord["start"]:
                layer[-1]["pitches"].update(chord["pitches"])
            else:
                layer[-1]["length"] = chord["start"]-layer[-1]["start"]
                layer.append(chord)
            cut += 1
        else:
            layers.append([chord])
    return layers, cut


def tidy(layer, s):
    """Write lengths the way a player reads them, not the way they were gated."""
    for i, chord in enumerate(layer):
        following = layer[i+1]["start"] if i+1 < len(layer) else None
        end = chord["start"]+chord["length"]
        if chord["short"]:
            # A short stroke is written up to an eighth, or to the next note or barline if sooner.
            room = (chord["start"]//s["bar"]+1)*s["bar"]-chord["start"]
            if following is not None:
                room = min(room, following-chord["start"])
            chord["length"] = min(room, max(chord["length"], Fraction(1, 2)))
            end = chord["start"]+chord["length"]
        if (chord["length"] >= 4*s["grid"] and end % (2*s["grid"])
                and (following is None or end+s["grid"] <= following)):
            # A longer note lifted one grid step early, for breath or bow, is written through.
            chord["length"] += s["grid"]


def band(velocity, level=None):
    """The dynamic a velocity falls in. A few velocities across a boundary keep the level."""
    new = next(i for i, (top, _) in enumerate(DYNAMICS) if velocity <= top or top == 127)
    if level is not None and new != level:
        nudged = velocity+(-4 if new > level else 4)
        if next(i for i, (top, _) in enumerate(DYNAMICS) if nudged <= top or top == 127) == level:
            return level
    return new


def dynamics(layer):
    """Mark each change of level. A louder note that the next one does not follow is an accent."""
    loud = [chord for chord in layer if isinstance(chord["velocity"], (int, float))]
    level = None
    for i, chord in enumerate(loud):
        new = band(chord["velocity"], level)
        if new == level:
            continue
        if level is not None and i+1 < len(loud):
            after = loud[i+1]["velocity"]
            if new > level and band(after, new) < new:
                chord["accent"] = True
                continue
            if new < level and band(after, level) == level:
                continue
        level = new
        chord["dynamic"] = DYNAMICS[new][1]


def write_layer(layer, bars, s, staff, primary, shared):
    """LilyPond music for one line, a bar per row. Returns the rows and the lyric syllables."""
    bar, pulse = s["bar"], s["pulse"]
    whole = "1*"+s["time"]
    pieces = {}
    for chord in layer:
        start, left, first = chord["start"], chord["length"], True
        while left > 0:
            b = int(start//bar)
            take = min(left, (b+1)*bar-start)
            pieces.setdefault(b, []).append((start-b*bar, take, chord, first, take == left))
            start, left, first = start+take, left-take, False
    rows, syllables = [], []
    empty, mode, plucked, sang, last_end = [], None, False, None, None
    if primary:
        dynamics(layer)

    def flush():
        if empty:
            count = len(empty)
            numbers = str(empty[0]+1) if count == 1 else f"{empty[0]+1}-{empty[-1]+1}"
            rows.append(f"{'R' if primary else 's'}{whole}{'*'+str(count) if count > 1 else ''} | % {numbers}")
            empty.clear()

    for b in range(bars):
        if primary and shared is not None:
            wanted = "\\voiceOne" if b in shared else "\\oneVoice"
            if wanted != mode:
                flush()
                rows.append(wanted)
                mode = wanted
        if b not in pieces:
            empty.append(b)
            continue
        flush()
        out, pos = [], Fraction(0)
        for at, take, chord, first, last in sorted(pieces[b], key=lambda piece: piece[0]):
            out += [("r" if primary else "s")+value(d) for d in rests(pos, at-pos, pulse)]
            names = [chord["pitches"][m] for m in sorted(chord["pitches"])] if staff["pitched"] else ["c'"]
            head = names[0] if len(names) == 1 else "<"+" ".join(names)+">"
            marks = ""
            if first:
                if chord["style"] in DOTTED:
                    marks += "-."
                if staff["key"] in BOWED and (chord["style"] == "pizzicato") != plucked:
                    plucked = not plucked
                    marks += '^"pizz."' if plucked else '^"arco"'
                if chord.get("accent"):
                    marks += "->"
                if chord.get("dynamic"):
                    marks += "\\"+chord["dynamic"]
                if staff["sung"] and primary:
                    rested = last_end is None or chord["start"] > last_end
                    syllables.append(chord["syllable"] if rested or chord["syllable"] != sang else None)
                    sang = chord["syllable"]
            last_end = chord["start"]+chord["length"]
            values = split(at, take, pulse)
            for j, d in enumerate(values):
                tremolo = ":32" if chord["style"] in TREMOLO and d >= Fraction(1, 4) else ""
                tie = "" if last and j+1 == len(values) else "~"
                out.append(head+value(d)+tremolo+(marks if j == 0 else "")+tie)
            pos = at+take
        out += [("r" if primary else "s")+value(d) for d in rests(pos, bar-pos, pulse)]
        rows.append(" ".join(out)+f" | % {b+1}")
    flush()
    return rows, syllables


def timeline(s, bars, marks):
    """Skips that carry the metre and keys, and for one staff the tempo and section names."""
    changes = {}
    for b, (name, _) in s["keys"]:
        changes.setdefault(b, []).append("\\key "+name)
    if marks:
        printed = None
        for b, bpm in s["tempo"]:
            # Compound metres count the dotted pulse.
            unit, shown = ("4.", round(bpm/1.5)) if s["pulse"] == Fraction(3, 2) else ("4", round(bpm))
            if printed is None or abs(shown-printed) >= 3:
                changes.setdefault(b, []).append(f"\\tempo {unit} = {shown}")
                printed = shown
        for b, text in s["marks"]:
            changes.setdefault(b, []).append("\\mark \\markup \\box "+quote(text))
    out, cursor = ["\\time "+s["time"]], 0
    for b in sorted(changes):
        if b >= bars:
            break
        if b > cursor:
            out.append(f"s1*{s['time']}*{b-cursor}")
            cursor = b
        out += changes[b]
    out.append(f"s1*{s['time']}*{bars-cursor}")
    if not marks:
        out.append('\\bar "|."')
    return "{ "+" ".join(out)+" }"


def clef_of(staff, chords):
    if not staff["pitched"]:
        return None
    if staff["clef"] not in (None, "auto"):
        return staff["clef"]
    pitches = sorted(m for chord in chords for m in chord["pitches"])
    return "treble" if pitches[len(pitches)//2] >= 57 else "bass"


def lilypond(project, **options):
    """LilyPond source for a score and a report of what it holds."""
    if not isinstance(project, dict) or project.get("kind") not in ("sfx", "bgm"):
        raise ValueError("kind must be sfx or bgm")
    s = settings(project, options)
    staves, stats = notes_of(project, s)
    hands = []
    for staff in staves.values():
        if staff["clef"] == "grand":
            # Two staves under one name, split at middle C.
            for clef, keep in (("treble", lambda m: m >= 60), ("bass", lambda m: m < 60)):
                notes = [dict(n, pitches={m: p for m, p in n["pitches"].items() if keep(m)}) for n in staff["notes"]]
                hands.append(dict(staff, clef=clef, grand=True, notes=[n for n in notes if n["pitches"]]))
        else:
            hands.append(dict(staff, grand=False))
    order = {row[1]: i for i, row in enumerate(ORCHESTRA)}
    hands.sort(key=lambda staff: (FAMILIES.index(staff["family"]), order.get(staff["key"], len(order)),
                                  staff["key"], staff["clef"] != "treble"))
    blocks, names, cut, count = [], [], 0, 0
    for staff in hands:
        ringing = staff["key"] in RINGING
        staff["layers"], clipped = layers_of(chords_of(staff["notes"]), ringing, 2 if ringing else 4)
        cut += clipped
        for layer in staff["layers"]:
            tidy(layer, s)
    end = max(chord["start"]+chord["length"] for staff in hands for layer in staff["layers"] for chord in layer)
    bars = max(1, math.ceil(end/s["bar"]))
    for staff in hands:
        layers = staff["layers"]
        # More than four lines of one instrument go to further staves.
        groups = [layers[i:i+4] for i in range(0, len(layers), 4)] or [[]]
        for number, group in enumerate(groups):
            shared = {int(b) for layer in group[1:] for chord in layer
                      for b in range(int(chord["start"]//s["bar"]),
                                     int(-(-(chord["start"]+chord["length"])//s["bar"])))}
            count += 1
            ident = f"v{count}"
            name = staff["name"]+(" "+"I"*(number+1) if len(groups) > 1 else "")
            clef = clef_of(staff, [chord for layer in group for chord in layer])
            body = ["\\global"]+(["\\timeline"] if not blocks and not names else [])
            if clef:
                body.append(f'\\clef "{clef}"')
            lyrics = None
            for i, layer in enumerate(group):
                rows, syllables = write_layer(layer, bars, s, staff, i == 0, shared if len(group) > 1 else None)
                side = "" if i == 0 else ("\\voiceTwo", "\\voiceThree", "\\voiceFour")[i-1]+"\n        "
                label = f' = "{ident}"' if i == 0 else ""
                body.append(f"\\new Voice{label} {{\n        {side}"+"\n        ".join(rows)+"\n      }")
                if i == 0 and staff["sung"] and any(syllables):
                    lyrics = " ".join(quote(text) if text else "_" for text in syllables)
            kind = "Staff" if staff["pitched"] else "RhythmicStaff"
            head = "" if staff["grand"] else (f" \\with {{ instrumentName = {quote(name)} "
                                             f"shortInstrumentName = {quote(staff['short'])} }}")
            text = f"\\new {kind}{head} <<\n      "+"\n      ".join(body)+"\n    >>"
            if lyrics:
                text += f'\n    \\new Lyrics \\lyricsto "{ident}" {{ {lyrics} }}'
            blocks.append((staff, text))
            if not staff["grand"] or staff["clef"] == "treble" or name not in names:
                names.append(name)
    # Bracket each family. A grand staff sits in its own brace with the name on it.
    score, i = [], 0
    for family in FAMILIES:
        members = []
        while i < len(blocks) and blocks[i][0]["family"] == family:
            staff, text = blocks[i]
            if staff["grand"]:
                both = [text]
                while i+1 < len(blocks) and blocks[i+1][0]["key"] == staff["key"]:
                    i += 1
                    both.append(blocks[i][1])
                text = (f"\\new PianoStaff \\with {{ instrumentName = {quote(staff['name'])} "
                        f"shortInstrumentName = {quote(staff['short'])} }} <<\n    "+"\n    ".join(both)+"\n    >>")
            members.append(text)
            i += 1
        if members:
            group = "ChoirStaff" if family == "choir" else "StaffGroup"
            score.append(f"\\new {group} <<\n    "+"\n    ".join(members)+"\n  >>")
    size = 18 if count <= 4 else 15 if count <= 10 else 12.5 if count <= 18 else 11
    header = "".join(f"  {field} = {quote(s[field])}\n" for field in ("title", "subtitle", "composer") if s[field])
    source = f"""\\version "{LILYPOND}"
% Written by SynthDive from a score. Edit the score and engrave again.
#(set-global-staff-size {size})
\\paper {{ #(set-paper-size "a4") indent = 30\\mm short-indent = 14\\mm }}
\\header {{
{header}  tagline = "Engraved with LilyPond from a SynthDive score"
}}
global = {timeline(s, bars, False)}
timeline = {timeline(s, bars, True)}
\\score {{
  <<
  {(chr(10)+"  ").join(score)}
  >>
  \\layout {{
    \\context {{ \\Staff \\RemoveEmptyStaves }}
    \\context {{ \\RhythmicStaff \\RemoveEmptyStaves }}
  }}
}}
"""
    report = dict(bars=bars, time=s["time"], staves=names, notes=stats["notes"], skipped=stats["skipped"],
                  cut_short=cut, grid=float(s["grid"]), mean_shift=round(stats["shift"]/stats["notes"], 4))
    return source, report


def program():
    found = shutil.which("lilypond")
    if not found:
        for path in ("/opt/homebrew/bin/lilypond", "/usr/local/bin/lilypond",
                     "/Applications/LilyPond.app/Contents/Resources/bin/lilypond"):
            if Path(path).is_file():
                return path
    return found


def engrave(project, path, **options):
    """Write notation beside or at a path ending in .ly or .pdf.

    A .pdf path also keeps the .ly source. Without LilyPond the source is still
    written, and the error says so.
    """
    path = Path(path)
    if path.suffix.lower() not in (".ly", ".pdf"):
        raise ValueError("Expected .ly or .pdf output")
    source, report = lilypond(project, **options)
    path.parent.mkdir(parents=True, exist_ok=True)
    ly = path.with_suffix(".ly")
    ly.write_text(source, encoding="utf8")
    report = {"ly": str(ly.resolve()), "pdf": None, **report}
    if path.suffix.lower() == ".pdf":
        binary = program()
        if not binary:
            raise ValueError(f"LilyPond is not installed, so no PDF was made. The notation is in {ly}")
        run = subprocess.run([binary, "--pdf", "-dno-point-and-click", "-o", str(path.with_suffix("")), str(ly)],
                             capture_output=True, text=True)
        if run.returncode or not path.is_file():
            lines = [line for line in run.stderr.splitlines() if line.strip()][-6:]
            raise ValueError("LilyPond failed: "+" / ".join(lines))
        report["pdf"] = str(path.resolve())
        report["lilypond_warnings"] = sum("warning" in line for line in run.stderr.splitlines())
    return report
