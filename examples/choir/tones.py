"""Orchestrate The Black Gate using four vocal colours without changing V3."""
import html
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

from synthdive import render
from synthdive.choir import SECTIONS, TONES, VOWELS
from synthdive.instruments import BANKS

from .battle import BARS, BEAT, PICKUP, GROUPS, score
from .render_battle import build
from .render import clip

HERE = Path(__file__).resolve().parent
OUT = HERE/"output"/"v4"


def casting(bar, voice, beats):
    """A register-specific answer to each phrase, including the final chord."""
    high = voice in SECTIONS[2:]
    if bar in (4, 5, 16, 17) or 28 <= bar < 32:
        return "pp"
    if 32 <= bar < 36:
        return "messa" if high and beats >= 1.6 else "pp"
    if 20 <= bar < 24:
        return ("messa" if beats > 1.5 else "pp") if high else "forte"
    if 36 <= bar < 40:
        return "forte"
    if 40 <= bar < 44:
        return "messa" if high or bar < 42 else "forte"
    if bar >= 44:
        if bar in (48, 49) and high:
            return "messa"
        return "forte"
    if bar in (6, 7, 10, 18, 24, 25) and high and beats >= 1.65:
        return "messa"
    if bar in (8, 9, 19, 26, 27) and not high:
        return "forte"
    return None


def battle(concert=False):
    project = score(concert)
    unit = BEAT if concert else 1
    for e in project["events"]:
        voice = e["voice"]
        if voice not in SECTIONS or e["pitch"] == "D2":
            continue
        # Recover each downbeat allowing for the advance of the vowel attack.
        pos = e["at"]/unit-(2.75 if concert else PICKUP)+.2
        bar = int(pos//4)
        if not concert:
            bar %= BARS
        tone = casting(bar, voice, e["duration"]/unit)
        if tone:
            e["voice"] = f"{voice}_{tone}"
            # These trims are constant per take. Keep the natural swell.
            trim = {"pp": .84, "messa": 1.08, "forte": .98}[tone]
            if tone == "forte" and voice in SECTIONS[:2] and bar in (20, 21, 22, 36, 37, 38, 39):
                trim = 1.11
            e["gain"] = round(e["gain"]*trim, 4)
    return project


def comparison():
    """The same short call in four casts, including the original mixed section."""
    events = []
    phrase = ((.08, "wa", 1.50, "D3 A3 F4 A4"), (1.89, "o", .90, "Bb2 F3 D4 Bb4"),
              (3.03, "a", 2.03, "D3 A3 F4 D5"), (5.39, "u", 1.47, "D3 A3 F4 A4"))
    for i, suffix in enumerate(("", "_pp", "_messa", "_forte")):
        # Integrated level offsets from the four isolated eight-second excerpts.
        trim = 10**((0, -.5, .5, -.6)[i]/20)
        for start, vowel, length, pitches in phrase:
            for j, (voice, pitch) in enumerate(zip(SECTIONS, pitches.split())):
                events.append(dict(voice=voice+suffix, pitch=pitch, at=round(i*8+start, 3),
                                   articulation=vowel, duration=length, release=.41, velocity=96,
                                   pan=(.15, -.25, .33, -.38)[j], gain=round((1.1, .94, .84, .8)[j]*trim, 5)))
    return dict(kind="sfx", seed=173, length=32, events=events, room=.145,
                reverb_seconds=1.45, peak_db=-2)


def examples():
    def save(name, project):
        render(project, OUT/(name+".wav"))
        (OUT/(name+".json")).write_text(json.dumps(project, indent=2)+"\n", encoding="utf8")

    save("voices", comparison())
    for tone in ("mixed", *TONES):
        for duration in ("short", "long"):
            for voice in (*SECTIONS, "choir"):
                for vowel in VOWELS:
                    demo = clip(voice, vowel, duration == "short")
                    for event in demo["events"]:
                        event["voice"] += "" if tone == "mixed" else "_"+tone
                    name = voice.removeprefix("choir_")
                    save(f"vowels/{tone}/{duration}/{name}-{vowel}", demo)


def player():
    credits = (BANKS/"CREDITS.txt").read_text(encoding="utf8")
    source = (HERE/"player.html").read_text(encoding="utf8")
    board = source.replace("{{VERSION}}", "4").replace("{{SOUNDS}}", "null")
    (OUT/"Choir.html").write_text(board.replace("{{CREDITS}}", html.escape(credits)), encoding="utf8")


def package():
    player()
    credits = OUT/"CREDITS.txt"
    credits.write_text((BANKS/"CREDITS.txt").read_text(encoding="utf8"), encoding="utf8")
    for archive, files in (
        ("Choir-Tones", sorted((OUT/"vowels").rglob("*.wav"))+[OUT/"voices.wav", OUT/"Choir.html",
                                                             OUT/"black-gate-boss.wav"]),
        ("Black-Gate-V4", [OUT/"black-gate-loop.wav", OUT/"black-gate-boss.wav",
                           *(OUT/"stems"/(g+".wav") for g in GROUPS)]),
    ):
        with ZipFile(OUT/(archive+".zip"), "w", ZIP_DEFLATED, compresslevel=5) as z:
            for f in (HERE/"TONES.md", HERE/"tones.py", HERE/"battle.py", HERE/"render_battle.py",
                      HERE/"score.py", HERE/"render.py", HERE/"context.json", credits, *files):
                z.write(f, Path(archive)/f.relative_to(HERE))
                if f.suffix == ".wav" and f.parent.name != "stems":
                    z.write(f.with_suffix(".json"), Path(archive)/f.relative_to(HERE).with_suffix(".json"))


if __name__ == "__main__":
    build(battle(True), OUT)
    build(battle(), OUT)
    examples()
    package()
