"""Hand a score to a DAW: a Standard MIDI File, one WAV stem per track and a reference mix.

Every DAW reads these, so the same folder serves all of them. The MIDI carries the notes
as written (a part once, not once per layer) for the DAW's own instruments. The stems
carry the sound SynthDive rendered: one per track with its part effects, and the room of
all of them as one reverb return. Together they sum to the reference mix before its soft clip.
"""
import json
import re
import struct
import wave
from pathlib import Path

import numpy as np

from . import licenses
from .audio import RATE
from .engine import deliver, number, perform
from .frets import TUNING
from .instruments import DRUMS
from .notation import midi_of, settings, to_beats
from .parts import PARTS

PPQ = 480
SHORT = .25
# General MIDI programs, counted from zero. A voice outside the table keeps the DAW's default sound.
PROGRAMS = {
    "piano": 0, "upright_piano": 0, "player_piano": 0, "yamaha_upright": 0, "glockenspiel": 9,
    "vibraphone": 11, "marimba": 12, "xylophone": 13, "tubular_bells": 14, "bell": 14,
    "acoustic_guitar": 25, "electric_guitar": 27, "finger_bass": 33, "pick_bass": 34, "bass": 38,
    "solo_violin": 40, "violin_section": 48, "viola_section": 48, "cello_section": 48, "solo_contrabass": 43,
    "strings": 48, "spiccato": 48, "pizzicato": 45, "pluck": 45, "harp": 46, "timpani": 47,
    "synth_choir": 52, "choir": 52, "vocal_chop": 54, "synth_vocal_chop": 54,
    "trumpet": 56, "muted_trumpet": 59, "trombone": 57, "tuba": 58, "horn": 60, "muted_horn": 60,
    "tenor_sax": 66, "oboe": 68, "bassoon": 70, "clarinet": 71, "piccolo": 72, "flute": 73,
    "sine": 79, "triangle": 80, "pad": 89,
}
# Unpitched voices as General MIDI percussion keys on channel 10.
PERCUSSION = {
    "kick": 36, "snare": 38, "hat": 42, "concert_bass_drum": 35, "orchestral_cymbal": 49, "tambourine": 54,
    "cowbell": 56, "bongo": 60, "conga": 63, "timbales": 65, "shaker": 70, "claves": 75,
    "orchestral_triangle": 81, "wind_chimes": 84,
}
# Kit pieces outside the General MIDI map play the nearest piece that is in it.
KIT = {"snare_ghost": 38, "flam": 38, "open_rimshot": 40, "closed_rimshot": 37, "snare_roll": 38,
       "roll_build": 38, "loose_hat": 46, "open_close_hat": 46}
# Built-in sampler drums, played without a pitch.
HOUSE = {"house.anchor": 36, "house.deck": 36, "house.snare": 38, "house.hands": 39, "house.tick": 42,
         "house.open": 46, "house.sand": 70, "house.splash": 55, "house.block": 76}
# The steps a person takes to open the folder, from each vendor's own manual. REAPER's come from
# its changelog and tutorials, Pro Tools' from the Pro Tools | First 12 help. Where a manual does
# not say whether the tempo or the placement carries over, the step says to set or check it.
DAWS = {
    "ableton": [
        "In Settings > Record, Warp & Launch, turn off Auto-Warp Long Samples so the stems keep their timing.",
        "Drag the .mid file onto a MIDI track in Arrangement View, or use Create > Import MIDI File. Answer Yes when asked to import the tempo.",
        "Select all the WAVs in stems/ and drag them to bar 1 in Arrangement View while holding Cmd (Mac) or Ctrl (Windows), so each gets its own track.",
        "Set the time signature by hand, and turn Warp off on any stem clip that shows it on.",
    ],
    "logic": [
        "Use File > Open on the .mid file. It opens as a new project with the tempo changes, the track names and one software instrument track per MIDI track.",
        "In the Smart Tempo project settings, set Project Tempo Mode to Keep Project Tempo and Set Imported Files To to Flex Off.",
        "Drag all the WAVs in stems/ to the empty area below the tracks and choose to create new tracks in the Add Files to Tracks dialog.",
        "Check that every stem starts at bar 1.",
    ],
    "garageband": [
        "Drag the .mid file from the Finder to the empty area below the tracks. It appears on software instrument tracks.",
        "Set the tempo and the time signature by hand from this result.",
        "Drag each WAV in stems/ from the Finder to the empty area below the tracks and line it up at the start.",
    ],
    "fl_studio": [
        "Import the .mid file from the File menu or drop it on the FL Studio window. Tick Create one channel per track and Import time signatures, and leave Realign events off.",
        "Set the tempo by hand from this result if the project does not show it.",
        "Drop all the WAVs in stems/ on the Playlist track headers at bar 1 so each gets its own track.",
        "In each stem's Channel Settings set Time stretching to (none). If clips still stretch, untick Read sample tempo information under F10 > General.",
    ],
    "reaper": [
        "Drag the .mid file into the track area. When asked, expand it onto separate tracks and import its tempo map.",
        "Drag all the WAVs in stems/ into the track area at the project start and choose separate tracks when asked.",
        "Decline any prompt to adjust the media to the project tempo.",
    ],
    "cubase": [
        "In Preferences, under MIDI > MIDI File, turn off Ignore Master Track Events on Merge so the file's tempo is kept.",
        "Set the project to 48 kHz in Project Setup, then use File > Import > MIDI File.",
        "Put the cursor at the project start, drag the WAVs in stems/ from MediaBay into the track list and choose different tracks.",
        "Check the tempo against this result, because importing into an open project can keep the project's own tempo.",
    ],
    "studio_one": [
        "Drag the .mid file from the Files tab of the Browser (F9) into empty space in the Arrange view.",
        "Drag the same .mid file onto the Tempo Track to take over its tempo map.",
        "Select all the WAVs in stems/ in the Browser and drag them in together without holding Ctrl or Cmd, so each gets its own track.",
        "In the Track Inspector, set the Tempo mode of each stem track to Don't Follow.",
    ],
    "bitwig": [
        "In Dashboard > Settings > Behavior > Audio Import, set Stretch behavior to Original speed [Raw] so the stems keep their timing.",
        "Drag the .mid file from the Browser Panel into the Arranger, then set the tempo and the time signature by hand from this result.",
        "Drag the WAVs in stems/ into the Arranger and put each on its own track at the start.",
    ],
    "pro_tools": [
        "Create a 48 kHz session, so the stems need no conversion.",
        "Use File > Import for the .mid file. In MIDI Import Options choose New Track and Session Start, and tick Import Tempo Map From MIDI File.",
        "Use File > Import for all the WAVs in stems/. In Audio Import Options choose New Track and the start of the session.",
        "Keep the stems off Elastic Audio tracks, which would conform them to the tempo.",
    ],
}


def track_of(event):
    """The track an event as written belongs to: its part, its sample or its voice."""
    if not isinstance(event, dict):
        return "other"
    if isinstance(event.get("part"), str):
        return event["part"]
    if event.get("voice") == "sampler" and isinstance(event.get("sample"), str):
        return event["sample"]
    # The dynamics of one choir section are one singer's line.
    return re.sub(r"^(choir_(?:bass|tenor|alto|soprano))_(?:pp|messa|forte)$", r"\1", str(event.get("voice", "other")))


def lead_voice(project, name, event):
    """The voice that names a track's instrument: the first layer of a part, else the voice itself."""
    if "part" not in event:
        return event["voice"]
    layers = project.get("parts", {}).get(name, {}).get("layers") or PARTS[name][1]
    return layers[0]["voice"]


def keys_of(event, voice):
    """MIDI keys the event sounds and whether they are percussion. Nothing for a sound without a pitch."""
    if voice in ("noise", "foley"):
        return [], False
    if event.get("voice") == "drums" or (voice == "drums" and "piece" in event):
        piece = event.get("piece")
        return [DRUMS[piece][0] or KIT[piece]] if piece in DRUMS else [], True
    if event.get("voice", voice) in PERCUSSION:
        return [PERCUSSION[event.get("voice", voice)]], True
    if event.get("sample") in HOUSE and "pitch" not in event and event.get("voice") == "sampler":
        return [HOUSE[event["sample"]]], True
    if isinstance(event.get("pitches"), list):
        pitches = event["pitches"]
    elif "pitch" in event:
        pitches = [event["pitch"]]
    elif voice in TUNING and type(event.get("string")) is int and type(event.get("fret")) is int:
        return [TUNING[voice][event["string"]-1]+event["fret"]], False
    else:
        pitches = []
    return [key for key in map(midi_of, pitches) if 0 <= key <= 127], False


def variable(value):
    """A MIDI variable-length quantity."""
    out = [value & 127]
    while value := value >> 7:
        out.append(value & 127 | 128)
    return bytes(reversed(out))


def chunk(events, end):
    """One MTrk from (tick, order, bytes) events, closed at `end`."""
    data, now = bytearray(), 0
    for tick, _, message in sorted(events, key=lambda e: e[:2]):
        data += variable(tick-now)+message
        now = tick
    data += variable(max(0, end-now))+b"\xff\x2f\x00"
    return b"MTrk"+struct.pack(">I", len(data))+bytes(data)


def text(kind, value):
    data = value.encode("utf8")
    return bytes([0xff, kind])+variable(len(data))+data


def midi_file(project, s, title):
    """The bytes of a format 1 file and, per track, what went into it."""
    lead = -to_beats(0, s)

    def tick(t):
        return max(0, round((to_beats(t, s)+lead)*PPQ))

    end = tick(project["length"])
    beats, unit = map(int, s["time"].split("/"))
    conductor = [(0, 0, text(3, title)),
                 (0, 1, bytes([0xff, 0x58, 4, beats, unit.bit_length()-1, 24, 8]))]
    for bar, bpm in s["tempo"]:
        at = round((bar*float(s["bar"])+lead)*PPQ) if bar else 0
        conductor.append((at, 2, b"\xff\x51\x03"+round(60e6/bpm).to_bytes(3, "big")))
    tracks = {}
    for event in project["events"]:
        name = track_of(event)
        voice = lead_voice(project, name, event)
        keys, percussion = keys_of(event, voice)
        track = tracks.setdefault(name, dict(name=name, voice=voice, percussion=percussion, notes=[], unpitched=0))
        if not keys:
            track["unpitched"] += 1
            continue
        at = event.get("at", 0)
        start = tick(at)
        # A hit with no written length is as short as the grid a drum part is counted on.
        stop = tick(at+event["duration"]) if "duration" in event else start+round(SHORT*PPQ)
        velocity = event.get("velocity", 80)
        for key in keys:
            track["notes"].append([start, max(start+1, min(stop, end)), key, velocity])
    chunks, summary, channel = [chunk(conductor, end)], [], 0
    for track in tracks.values():
        row = dict(name=track["name"], notes=len(track["notes"]))
        if track["unpitched"]:
            row["without_pitch"] = track["unpitched"]
        summary.append(row)
        if not track["notes"]:
            continue
        if track["percussion"]:
            use = 9
        else:
            # Channel 10 is percussion. Past fifteen tracks the channels come round again.
            use, channel = channel + (channel >= 9), (channel+1) % 15
        events = [(0, 0, text(3, track["name"]))]
        program = None if track["percussion"] else PROGRAMS.get(track["voice"], 52 if track["voice"].startswith("choir_") else None)
        if program is not None:
            events.append((0, 1, bytes([0xc0 | use, program])))
            row["program"] = program
        row["channel"] = use+1
        last = {}
        for note in sorted(track["notes"]):
            # A key struck again while it sounds ends the earlier note there.
            earlier = last.get(note[2])
            if earlier and earlier[1] > note[0]:
                earlier[1] = note[0]
            last[note[2]] = note
        for start, stop, key, velocity in track["notes"]:
            if stop > start:
                events.append((start, 3, bytes([0x90 | use, key, velocity])))
                events.append((stop, 2, bytes([0x80 | use, key, 0])))
        chunks.append(chunk(events, end))
    header = b"MThd"+struct.pack(">IHHH", 6, 1, len(chunks), PPQ)
    return header+b"".join(chunks), summary


def write_stem(path, sound, gain):
    """24-bit PCM, so a quiet stem keeps its detail under the level of the mix."""
    pcm = np.clip(np.rint(sound*(gain*8388607)), -8388607, 8388607).astype("<i4")
    with wave.open(str(path), "wb") as out:
        out.setparams((2, 3, RATE, 0, "NONE", ""))
        out.writeframes(pcm.view(np.uint8).reshape(-1, 4)[:, :3].tobytes())
    return round(float(20*np.log10(max(1e-10, np.abs(pcm).max()/8388607))), 2)


def export_daw(project, folder, *, name="song", daw=None, stems=True, base_dir=".", cc0_only=False):
    """Write the folder and return what a person needs to open it in their DAW."""
    if daw is not None and daw not in DAWS:
        raise ValueError(f"daw must be one of {tuple(DAWS)}")
    if not re.fullmatch(r"[\w.-]+", name):
        raise ValueError("name may hold letters, digits, dots, dashes and underscores")
    folder = Path(folder)
    if folder.is_file():
        raise ValueError(f"Expected a folder: {folder}")
    mix_path = folder/f"{name}_mix.wav"
    written = project.get("events") if isinstance(project, dict) else None
    names = [track_of(event) for event in written] if isinstance(written, list) else []
    # Without stems this is the render itself, and nothing is held per track.
    parts, report, credits = perform(project, mix_path, base_dir=base_dir, split=names.__getitem__ if stems else None)
    if credits and cc0_only:
        raise ValueError(licenses.refusal(credits))
    peak = number(project, "peak_db", -60, 0, -1)
    try:
        s = settings(project, {})
        title = s["title"] or name
        data, tracks = midi_file(project, s, title)
    except (KeyError, TypeError, IndexError) as exc:
        raise ValueError(f"Cannot write this score as MIDI: {exc}") from exc
    folder.mkdir(parents=True, exist_ok=True)
    (folder/f"{name}.mid").write_bytes(data)
    room = parts.pop(None, None) if stems else None
    total = sum(parts.values(), np.zeros_like(next(iter(parts.values())), dtype=float)) if stems else parts
    if room is not None:
        total += room
    loudest = float(np.abs(total).max())
    if not np.isfinite(loudest) or loudest < 1e-9:
        raise ValueError("Empty or invalid mix")
    result = dict(folder=str(folder.resolve()), midi=f"{name}.mid", mix=mix_path.name, loop=report["loop"],
                  time=s["time"], tempo=s["tempo"][0][1] if len(s["tempo"]) == 1 else
                  [[bar+1, bpm] for bar, bpm in s["tempo"]],
                  seconds=round(len(total)/RATE, 3), tracks=tracks)
    lead = -to_beats(0, s)
    if lead:
        result["first_bar_at_beats"] = round(lead, 4)
    if stems:
        # One gain for every stem: the sum reaches the score's peak and no single stem clips.
        sounds = [*parts.values(), *([] if room is None else [room])]
        gain = min(10**(peak/20)/loudest, .98/max(float(np.abs(x).max()) for x in sounds))
        (folder/"stems").mkdir(exist_ok=True)
        for old in (folder/"stems").glob("[0-9][0-9]_*.wav"):
            old.unlink()
        for i, track in enumerate((t for t in tracks if t["name"] in parts), 1):
            track["stem"] = f"stems/{i:02}_{re.sub(r'[^A-Za-z0-9._-]+', '_', track['name'])}.wav"
            track["peak_dbfs"] = write_stem(folder/track["stem"], parts[track["name"]], gain)
        if room is not None:
            result["reverb_stem"] = f"stems/{len(parts)+1:02}_reverb.wav"
            write_stem(folder/result["reverb_stem"], room, gain)
        result["stem_gain_db"] = round(20*np.log10(gain), 4)
        soft_clip = project.get("soft_clip", 0)
        if soft_clip:
            # The clip shapes the sum, so only the reference mix has it.
            np.tanh(total*soft_clip, out=total)
            result["soft_clip_on_mix_only"] = soft_clip
    mixed = deliver(total, mix_path, peak, report, credits)
    for field in ("attribution_required", "licenses", "credits_file"):
        if field in mixed:
            result[field] = mixed[field]
    if daw:
        result["daw"] = daw
        result["import"] = DAWS[daw]
    (folder/"export.json").write_text(json.dumps(result, indent=1, ensure_ascii=False)+"\n", encoding="utf8")
    return result


def brief(result):
    """What to tell the person, without the per-track detail that export.json keeps."""
    out = {k: v for k, v in result.items() if k not in ("tracks", "tempo", "stem_gain_db", "reverb_stem")}
    tempo = result["tempo"]
    out["tempo"] = tempo if not isinstance(tempo, list) else f"{tempo[0][1]}, then {len(tempo)-1} changes in the MIDI file"
    out["tracks"] = [t["name"] for t in result["tracks"]]
    out["stems"] = sum("stem" in t for t in result["tracks"]) + ("reverb_stem" in result)
    quiet = [t["name"] for t in result["tracks"] if not t["notes"]]
    if quiet:
        out["audio_only"] = quiet
    out["details"] = "export.json"
    return out
