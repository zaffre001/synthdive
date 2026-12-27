"""Render the editable examples and standalone choir pad from the repository root."""
import base64
import html
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from synthdive import preset, render
from synthdive.choir import SECTIONS, VOWELS
from synthdive.instruments import BANKS

from .score import black_gate

HERE = Path(__file__).resolve().parent
OUT = HERE/"output"/"v2"


def clip(section, vowel, short):
    # Keep the same voicing across all pads. Leave the four separate parts dry.
    ensemble = section == "choir"
    score = preset("choir_satb" if ensemble else section, seed=7)
    score["events"] = [dict(event, at=0, duration=.32 if short else 3, release=.23 if short else .57)
                       for event in score["events"] if event["articulation"] == vowel]
    score["length"] = (2.45 if short else 5.2) if ensemble else (.58 if short else 3.6)
    score["peak_db"] = -3
    if not ensemble:
        score["room"] = 0
    return score


def main():
    files = []
    sounds = {}

    def save(name, score):
        source, wav = OUT/(name+".json"), OUT/(name+".wav")
        render(score, wav)
        source.write_text(json.dumps(score, indent=2)+"\n", encoding="utf8")
        files.extend((source, wav))
        sounds[name] = base64.b64encode(wav.read_bytes()).decode("ascii")

    save("black-gate", black_gate())
    save("sections", preset("choir_vowels", seed=7))
    for duration in ("short", "long"):
        for voice in (*SECTIONS, "choir"):
            section = voice.removeprefix("choir_")
            for vowel in VOWELS:
                save(f"{duration}/{section}-{vowel}", clip(voice, vowel, duration == "short"))

    credit = (BANKS/"CREDITS.txt").read_text(encoding="utf8").split("SynthDive — wordless choir", 1)[1]
    credits = OUT/"CREDITS.txt"
    credits.write_text("SynthDive — wordless choir"+credit, encoding="utf8")
    template = (HERE/"player.html").read_text(encoding="utf8").replace("{{VERSION}}", "2").replace(
        "{{CREDITS}}", html.escape(credits.read_text(encoding="utf8")))
    board = OUT/"SynthDive-Choir.html"
    board.write_text(template.replace("{{SOUNDS}}", json.dumps(sounds)), encoding="utf8")
    archive = OUT/"SynthDive-Choir.zip"
    with ZipFile(archive, "w", ZIP_DEFLATED) as package:
        # The extracted player can reference its neighbouring WAVs directly.
        package.writestr(str(Path("SynthDive-Choir")/board.relative_to(HERE)), template.replace("{{SOUNDS}}", "null"))
        for file in [*files, credits, HERE/"README.md", HERE/"context.json", HERE/"score.py"]:
            package.write(file, Path("SynthDive-Choir")/file.relative_to(HERE))
    print(board, archive, sep="\n")


if __name__ == "__main__":
    main()
