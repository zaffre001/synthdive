import argparse
import json
import sys
from pathlib import Path

from . import preset, render
from .foley import catalog
from . import bass, bowed
from .electric import ARTICULATIONS, BEND_RANGES
from .engine import VOICES
from .frets import TUNING, TECHNIQUES
from .harmonics import PINCH_RANGES
from .instruments import DRUMS, PROGRAMS
from .parts import catalog as parts
from .presets import BGM, SFX


def main():
    parser = argparse.ArgumentParser(prog="synthdive")
    commands = parser.add_subparsers(dest="cmd", required=True)
    commands.add_parser("list")
    for cmd in ("sfx", "bgm", "render"):
        p = commands.add_parser(cmd)
        if cmd == "render":
            p.add_argument("score", help="JSON path or - for stdin")
        else:
            p.add_argument("name", choices=SFX if cmd == "sfx" else BGM)
            p.add_argument("--seed", type=int, default=0)
            p.add_argument("--score-out", type=Path)
        if cmd == "bgm":
            p.add_argument("--bpm", type=float)
            p.add_argument("--bars", type=int, default=8)
        p.add_argument("-o", "--output", required=True, type=Path)
    args = parser.parse_args()
    try:
        if args.cmd == "list":
            result = dict(sfx=SFX, bgm=BGM, voices=VOICES, drum_pieces=list(DRUMS),
                          tunings=TUNING, techniques=TECHNIQUES,
                          articulation_midi_ranges={"pinch_harmonic": PINCH_RANGES,
                              **{k: {"strings": v} for k, v in bowed.ARTICULATIONS.items()},
                              **{k: {"electric_guitar": v} for k, v in ARTICULATIONS.items()},
                              **{k: dict.fromkeys(bass.VOICES, v) for k, v in bass.ARTICULATIONS.items()}},
                          bend_start_midi_ranges=BEND_RANGES,
                          midi_ranges={k: v[:2] for k, v in PROGRAMS.items()},
                          parts=parts(),
                          foley={k: dict(category=v["category"], seconds=v["seconds"],
                                         ambient=v["ambient"], hits=v["hits"])
                                 for k, v in catalog().items()})
        else:
            if args.cmd == "render":
                score = json.loads(sys.stdin.read() if args.score == "-" else
                                   Path(args.score).read_text(encoding="utf8"))
            else:
                score = preset(args.name, args.seed, getattr(args, "bpm", None),
                               getattr(args, "bars", 8))
                if args.score_out and args.score_out.suffix.lower() != ".json":
                    raise ValueError("Expected .json score")
            result = render(score, args.output)
            if getattr(args, "score_out", None):
                args.score_out.parent.mkdir(parents=True, exist_ok=True)
                args.score_out.write_text(json.dumps(score, indent=2)+"\n", encoding="utf8")
                result["score"] = str(args.score_out.resolve())
        print(json.dumps(result))
    except (ValueError, OSError) as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
