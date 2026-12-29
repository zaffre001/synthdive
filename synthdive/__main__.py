import argparse
import json
import os
import re
import sys
from pathlib import Path

from . import analyze_sample, engrave, preset, record_sample, render, sample_score
from .daw import DAWS, brief, export_daw
from .foley import catalog
from . import bass, bowed, choir, dx7, fm, harp, licenses, marimba, piano, picking, vcsl, vocals, vsco, winds
from . import orchestral_percussion as percussion
from . import recordings
from .electric import ARTICULATIONS, BEND_RANGES
from .engine import LIBRARIES, VOICES
from .frets import TUNING, TECHNIQUES
from .forms import FORMS, full_length, sections
from .harmonics import PINCH_RANGES
from .house import PATCHES
from .instruments import DRUMS, PROGRAMS
from .parts import catalog as parts
from .presets import BGM, SFX
from .sampler import MODES
from .sfx_styles import ACTIONS, STYLES
from .skills import NAMES, skill as install_skill
from .nonghyeon import SHAPES
from .tones import TONES, set_tone


def pitch_value(value):
    try:
        return float(value)
    except ValueError:
        return value


def effect_options(parser, *, loop=False):
    parser.add_argument("--fx", action="append", choices=TONES,
                        help="Replace guitar tone or process a sample. Repeat in signal order.")
    if loop:
        parser.add_argument("--fx-part", help="Select lead or guitars on a band preset")
    else:
        parser.add_argument("--tail", type=float, default=0, help="Extra seconds for echo and reverb")


def sample_commands(commands):
    sound = commands.add_parser("sound", help="Plan OpenAI Sound generations or map the resulting WAVs")
    stages = sound.add_subparsers(dest="stage", required=True)
    plan = stages.add_parser("plan", help="Write one request per take for the Codex Sound plugin (offline)")
    plan.add_argument("recipe", type=Path)
    plan.add_argument("-o", "--output", required=True, type=Path)
    build = stages.add_parser("build", help="Analyze local takes and write a playable sampler score")
    build.add_argument("plan", type=Path)
    build.add_argument("-o", "--output", required=True, type=Path)
    record = commands.add_parser("record", help="Record a microphone take with FFmpeg")
    record.add_argument("--seconds", required=True, type=float)
    record.add_argument("--device", help="Input device name or index")
    record.add_argument("-o", "--output", required=True, type=Path)
    analyze = commands.add_parser("analyze", help="Measure a WAV and estimate its root pitch")
    sample = commands.add_parser("sample", help="Edit a WAV and optionally write a reusable score")
    for parser in (analyze, sample):
        parser.add_argument("path", type=Path)
        parser.add_argument("--start", type=float, default=0, help="Source start in seconds")
        parser.add_argument("--end", type=float, help="Source end in seconds")
    sample.add_argument("--reverse", action="store_true")
    sample.add_argument("--root", type=pitch_value, default="auto", help="Source pitch (note, Hz or auto)")
    sample.add_argument("--pitch", type=pitch_value, help="Target pitch (note or Hz)")
    sample.add_argument("--transpose", type=float, default=0, help="Relative shift in semitones")
    sample.add_argument("--tune-cents", type=float, default=0)
    sample.add_argument("--nonghyeon", choices=SHAPES, help="String pressure gesture")
    sample.add_argument("--pluck-response", action="store_true", help="Soften light plucks and lift their tails")
    sample.add_argument("--key", help="Target loop key, e.g. F#m (keeps the original scale type)")
    sample.add_argument("--source-key", help="Original loop key (default from filename)")
    sample.add_argument("--mode", choices=MODES, help="Default classic, or stretch with key or timing options")
    timing = sample.add_mutually_exclusive_group()
    timing.add_argument("--duration", type=float, help="Target length in seconds")
    timing.add_argument("--stretch", type=float, help="Length multiplier, independent of pitch")
    timing.add_argument("--bpm", type=float, help="Target tempo for a loop")
    sample.add_argument("--source-bpm", type=float, help="Original tempo (default from filename)")
    sample.add_argument("--attack", type=float, default=.0004)
    sample.add_argument("--release", type=float, default=0)
    sample.add_argument("--score-out", type=Path)
    effect_options(sample)
    sample.add_argument("-o", "--output", required=True, type=Path)


def main():
    parser = argparse.ArgumentParser(prog="synthdive")
    commands = parser.add_subparsers(dest="cmd", required=True)
    commands.add_parser("list")
    credits = commands.add_parser("credits", help="Combine the credits of rendered files into one list")
    credits.add_argument("paths", nargs="+", type=Path, help="Folders of renders or .credits.txt files")
    credits.add_argument("-o", "--output", type=Path, help="Write the combined credits to this .txt")
    skill = commands.add_parser("skill", help="Check or install an optional Codex skill")
    skill.add_argument("action", choices=("status", "install"))
    skill.add_argument("name", choices=NAMES)
    banks = commands.add_parser("banks", help="Check or download the recorded banks that a PyPI install leaves out")
    banks.add_argument("action", choices=("status", "install"))
    banks.add_argument("names", nargs="*", help="Banks to install, as `banks status` names them")
    banks.add_argument("--all", action="store_true", help="Install every missing bank")
    sample_commands(commands)
    daw = commands.add_parser("daw", help="Write a MIDI file, WAV stems and a reference mix for a DAW")
    daw.add_argument("score", help="JSON path or - for stdin")
    daw.add_argument("--daw", choices=tuple(DAWS), help="Add the import steps for this DAW to the result")
    daw.add_argument("--name", help="Base name of the files (default: the score's file name)")
    daw.add_argument("--no-stems", action="store_true", help="Write the MIDI file and the mix only")
    daw.add_argument("--cc0-only", action="store_true",
                     help="Refuse a score that uses recordings requiring attribution")
    daw.add_argument("--fetch", action="store_true", help="Download the recorded banks this score needs")
    daw.add_argument("-o", "--output", required=True, type=Path, help="Folder to write")
    notation = commands.add_parser("engrave", help="Write a score as LilyPond notation, or a PDF with LilyPond")
    notation.add_argument("score", help="JSON path or - for stdin")
    for field in ("title", "subtitle", "composer"):
        notation.add_argument("--"+field)
    notation.add_argument("--time", help="Time signature, e.g. 6/8 (default 4/4)")
    notation.add_argument("--key", help="Key signature, e.g. Bb or F#m (default C)")
    notation.add_argument("--tempo", type=float, help="Quarter notes per minute of a score timed in seconds")
    notation.add_argument("--offset", type=float, help="Where bar 1 starts, in the score's own time unit")
    notation.add_argument("--grid", type=float, help="Rounding grid in quarter notes: 1, 0.5, 0.25 or 0.125")
    notation.add_argument("--voices", nargs="+", help="Engrave only these voices")
    notation.add_argument("-o", "--output", required=True, type=Path, help=".ly, or .pdf to also run LilyPond")
    for cmd in ("sfx", "bgm", "render"):
        p = commands.add_parser(cmd)
        if cmd == "render":
            p.add_argument("score", help="JSON path or - for stdin")
        else:
            p.add_argument("name", choices=tuple(dict.fromkeys(SFX + ACTIONS)) if cmd == "sfx" else BGM)
            p.add_argument("--seed", type=int, default=0)
            p.add_argument("--score-out", type=Path)
            effect_options(p, loop=cmd == "bgm")
        if cmd == "sfx":
            p.add_argument("--style", choices=STYLES,
                           help=f"Sound design for {', '.join(ACTIONS)}")
        if cmd == "bgm":
            p.add_argument("--bpm", type=float)
            p.add_argument("--bars", type=int, help="Override preset length (8 for the original clip)")
        p.add_argument("--cc0-only", action="store_true",
                       help="Refuse a score that uses recordings requiring attribution")
        p.add_argument("--fetch", action="store_true", help="Download the recorded banks this render needs")
        p.add_argument("-o", "--output", required=True, type=Path)
    args = parser.parse_args()
    recordings.FETCH = getattr(args, "fetch", False)
    try:
        if args.cmd == "skill":
            result = install_skill(args.action, args.name)
        elif args.cmd == "banks":
            result = (recordings.status() if args.action == "status" else
                      recordings.install(args.names, args.all))
        elif args.cmd == "daw":
            score = json.loads(sys.stdin.read() if args.score == "-" else
                               Path(args.score).read_text(encoding="utf8"))
            result = brief(export_daw(score, args.output, daw=args.daw, stems=not args.no_stems,
                                name=args.name or ("song" if args.score == "-" else
                                                   re.sub(r"[^\w.-]+", "_", Path(args.score).stem)),
                                base_dir=Path.cwd() if args.score == "-" else Path(args.score).parent,
                                cc0_only=args.cc0_only))
        elif args.cmd == "engrave":
            score = json.loads(sys.stdin.read() if args.score == "-" else
                               Path(args.score).read_text(encoding="utf8"))
            result = engrave(score, args.output, **{k: v for k, v in vars(args).items()
                                                    if k not in ("cmd", "score", "output")})
        elif args.cmd == "credits":
            result = licenses.combine(args.paths, args.output)
        elif args.cmd == "sound":
            from .sound import write_plan
            from .sample_bank import write_bank
            if args.stage == "plan":
                result = write_plan(args.recipe, args.output)
            else:
                result = write_bank(args.plan, args.output)
        elif args.cmd == "analyze":
            result = analyze_sample(args.path, start=args.start, end=args.end)
        elif args.cmd == "record":
            result = record_sample(args.output, args.seconds, device=args.device)
        elif args.cmd == "list":
            ranges = {style: {"strings": limits} for style, limits in bowed.ARTICULATIONS.items()}
            ranges["key_release"] = {"piano": PROGRAMS["piano"][:2]}
            for style, limits in harp.RANGES.items():
                ranges[style] = {"harp": limits}
            for style in marimba.ARTICULATIONS:
                ranges[style] = {"marimba": PROGRAMS["marimba"][:2]}
            for style in percussion.ARTICULATIONS["timpani"]:
                ranges.setdefault(style, {})["timpani"] = PROGRAMS["timpani"][:2]
            for style, limits in percussion.GLOCK_RANGES.items():
                ranges.setdefault(style, {})["glockenspiel"] = limits
            for style in winds.ARTICULATIONS:
                ranges.setdefault(style, {}).update({v: PROGRAMS[v][:2] for v in winds.WINDS})
            midi_ranges = {k: v[:2] for k, v in PROGRAMS.items()}
            midi_ranges.update(vocals.RANGES)
            for voice, styles in vocals.ARTICULATIONS.items():
                for style in styles:
                    ranges.setdefault(style, {})[voice] = vocals.RANGES[voice]
            for voice, library in LIBRARIES.items():
                if voice not in library.pitched:
                    continue
                styles = library.pitched[voice]
                for style in styles:
                    ranges.setdefault(style, {})[voice] = library.limits_for(voice, style)
                midi_ranges[voice] = ranges[styles[0]][voice]
            for style, limits in (ARTICULATIONS | picking.RANGES).items():
                ranges.setdefault(style, {})["electric_guitar"] = limits
            for style, limits in bass.ARTICULATIONS.items():
                ranges.setdefault(style, {}).update(dict.fromkeys(bass.VOICES, limits))
            result = dict(sfx=SFX, sfx_styles={key: ACTIONS for key in STYLES},
                          bgm=BGM, bgm_forms={k: dict(sections(k, full_length(k))) for k in FORMS},
                          voices=VOICES, sampler_modes=MODES, sampler_nonghyeon=SHAPES,
                          sampler_patches=PATCHES,
                          vocal_articulations=vocals.BANK.styles | vocals.ARTICULATIONS,
                          choir_articulations=choir.BANK.styles | choir.TONE_BANK.styles,
                          drum_pieces=list(DRUMS), orchestral_percussion_articulations=percussion.ARTICULATIONS,
                          hand_percussion_articulations=percussion.HAND_ARTICULATIONS,
                          hand_drum_articulations=percussion.HAND_DRUM_ARTICULATIONS,
                          bright_percussion_articulations=percussion.BRIGHT_ARTICULATIONS,
                          vsco_articulations=vsco.STYLES, vcsl_articulations=vcsl.STYLES,
                          tx81z_patches=(*vcsl.TX81Z, *fm.EA1, *fm.UNPITCHED),
                          fm_articulations=fm.BANK.styles, dx7_articulations=dx7.BANK.styles,
                          dx7_patches=dx7.RECORDINGS,
                          dx7_recreations={"hexter": dx7.HEXTER, "dexed": dx7.DEXED},
                          tunings=TUNING, techniques=TECHNIQUES, piano_articulations=piano.ARTICULATIONS,
                          harp_articulations=harp.ARTICULATIONS, marimba_articulations=marimba.ARTICULATIONS,
                          articulation_midi_ranges={"pinch_harmonic": PINCH_RANGES, **ranges},
                          bend_start_midi_ranges=BEND_RANGES,
                          midi_ranges=midi_ranges,
                          parts=parts(), guitar_fx=TONES,
                          attribution_sources=licenses.catalog(),
                          foley={k: dict(category=v["category"], seconds=v["seconds"],
                                         ambient=v["ambient"], hits=v["hits"])
                                 for k, v in catalog().items()})
        else:
            base_dir = Path.cwd()
            score_out = getattr(args, "score_out", None)
            if score_out and score_out.suffix.lower() != ".json":
                raise ValueError("Expected .json score")
            if args.cmd == "render":
                if args.score != "-":
                    base_dir = Path(args.score).parent
                score = json.loads(sys.stdin.read() if args.score == "-" else
                                   Path(args.score).read_text(encoding="utf8"))
            elif args.cmd == "sample":
                score = sample_score(**{k: v for k, v in vars(args).items()
                                        if k not in ("cmd", "output", "score_out", "fx", "tail")})
            else:
                score = preset(args.name, args.seed, getattr(args, "bpm", None),
                               getattr(args, "bars", None), style=getattr(args, "style", None))
            if args.cmd != "render":
                set_tone(score, args.fx, getattr(args, "fx_part", None), sample=args.cmd == "sample")
                tail = getattr(args, "tail", 0)
                if not 0 <= tail <= 120:
                    raise ValueError("tail must be 0–120 seconds")
                score["length"] += tail
            result = render(score, args.output, base_dir=base_dir,
                            cc0_only=getattr(args, "cc0_only", False))
            if args.cmd == "bgm" and (plan := sections(args.name, score["length"] // 4)):
                result["section_bars"] = dict(plan)
            if score_out:
                score_out.parent.mkdir(parents=True, exist_ok=True)
                if args.cmd == "sample":
                    score["samples"]["source"]["file"] = os.path.relpath(args.path, score_out.parent)
                score_out.write_text(json.dumps(score, indent=2)+"\n", encoding="utf8")
                result["score"] = str(score_out.resolve())
        print(json.dumps(result))
    except (ValueError, OSError) as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
