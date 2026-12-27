"""Run python3 -m examples.orbit7.render in the repository root."""
import base64
import html
import json
import wave
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import numpy as np

from synthdive import render
from synthdive.audio import RATE
from synthdive.foley import catalog
from .helmet import mix_score, sources as stem_scores, without_radio
from .sounds import DURATION, LOOKS, SCENE, SECONDS, cabin, score

HERE = Path(__file__).resolve().parent
OUT = HERE / "output"
# Times for both the exported comparison and interactive playback.
STEP = 1
GROUP = 2.2
LEAD = .1


def write_pcm(path, samples):
    if np.max(np.abs(samples)) >= 32767:
        raise ValueError(f"Mix would clip in {path}")
    with wave.open(str(path), "wb") as f:
        f.setparams((2, 2, RATE, 0, "NONE", ""))
        f.writeframes(samples.astype("<i2").tobytes())


def mix_at(target, at, clip):
    start = round(at*RATE)
    target[start:start+len(clip)] += clip


def scene(ambience, sounds, choices):
    mix = ambience.copy()
    for at, action in SCENE:
        mix_at(mix, at, sounds[choices[action], action])
    return mix


def comparison(samples, looks):
    pairs = np.zeros((round(GROUP*len(DURATION)*RATE), 2), dtype=np.int32)
    for i, action in enumerate(DURATION):
        for j, look in enumerate(looks):
            clip = samples[look, action]
            if len(clip) > STEP*RATE:
                raise ValueError(f"Pair overlaps for {action}")
            mix_at(pairs, i*GROUP+j*STEP+LEAD, clip)
    return pairs


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    files = [HERE / "README.md", HERE / "context.json"]
    sources, samples, assets = set(), {}, {}

    def make(name, project, *, embed=True):
        source = OUT / f"{name}.json"
        wav = OUT / f"{name}.wav"
        render(project, wav, base_dir=source.parent)
        source.write_text(json.dumps(project, indent=2)+"\n", encoding="utf8")
        files.extend([source, wav])
        sources.update(e["clip"] for e in project["events"] if "clip" in e)
        if not embed:
            return
        with wave.open(str(wav), "rb") as f:
            raw = f.readframes(f.getnframes())
            pcm = np.frombuffer(raw, "<i2").reshape(-1, 2).astype(np.int32)
        peaks = np.abs(pcm).max(axis=1)
        assets[name] = dict(wav=base64.b64encode(wav.read_bytes()).decode(),
                            shape=[round(100*x.max()/peaks.max()) for x in np.array_split(peaks, 48)])
        return pcm

    def save(name, pcm):
        path = OUT / name
        write_pcm(path, pcm)
        files.append(path)

    bed = make("cabin", cabin())
    scenes = []
    for look in LOOKS:
        for action in DURATION:
            samples[look, action] = make(f"{look}/{action}", score(action, look))
        mission = scene(bed, samples, dict.fromkeys(DURATION, look))
        save(f"{look}/scene.wav", mission)
        scenes.append(mission)
    save("compare.wav", comparison(samples, LOOKS))
    save("scenes.wav", np.vstack(scenes))

    second = OUT / "helmet"
    for action in DURATION:
        for name, project in stem_scores(action).items():
            make(f"helmet/stems/{action}-{name}", project, embed=False)
        project = mix_score(action)
        clip = make(f"helmet/{action}", project)
        samples["helmet", action] = clip
        samples["muted", action] = make(f"helmet/{action}-muted", without_radio(project, second))
    revised = scene(bed, samples, dict.fromkeys(DURATION, "helmet"))
    muted = scene(bed, samples, dict.fromkeys(DURATION, "muted"))
    save("helmet/scene.wav", revised)
    save("helmet/scene-muted.wav", muted)
    save("helmet/compare.wav", comparison(samples, ("cartoon", "helmet")))
    save("helmet/scenes.wav", np.vstack([scenes[0], revised]))
    save("helmet/before-after.wav", np.vstack([scenes[1], revised]))

    credits = OUT / "credits.txt"
    rows = []
    recordings = catalog()
    for key in sorted(sources):
        c = recordings[key]
        rows.append(f"{key} · {c['title']} · {c['author']} · {c['license']} · {c['source']}")
    credits.write_text("\n".join(rows)+"\n", encoding="utf8")
    timeline = OUT / "timeline.json"
    data = dict(looks=LOOKS, duration=DURATION, events=SCENE, seconds=SECONDS,
                step=STEP, group=GROUP, lead=LEAD)
    timeline.write_text(json.dumps(data, indent=2)+"\n", encoding="utf8")
    board = OUT / "Orbit7-Helmet.html"
    page = (HERE / "player.html").read_text(encoding="utf8")
    # Preserve the first listening round as its own, self-contained player.
    first = OUT / "Orbit7.html"
    if not first.exists():
        original = {k: v for k, v in assets.items() if not k.startswith("helmet/")}
        v1 = page.replace("{{DATA}}", json.dumps(data)).replace("{{AUDIO}}", json.dumps(original))
        first.write_text(v1.replace("{{CREDITS}}", html.escape(credits.read_text(encoding="utf8"))),
                         encoding="utf8")
    data["looks"] = ["cartoon", "helmet"]
    revised_timeline = second / "timeline.json"
    revised_timeline.write_text(json.dumps(data, indent=2)+"\n", encoding="utf8")
    files.append(revised_timeline)
    page = page.replace("{{DATA}}", json.dumps(data)).replace("{{AUDIO}}", json.dumps(assets))
    board.write_text(page.replace("{{CREDITS}}", html.escape(credits.read_text(encoding="utf8"))),
                     encoding="utf8")
    files.extend([board, first, credits, timeline])
    archive = OUT / "Orbit7-Helmet.zip"
    with ZipFile(archive, "w", ZIP_DEFLATED) as package:
        for path in files:
            package.write(path, Path("Orbit7-SFX") / path.relative_to(HERE))
    print(board, second / "scene.wav", second / "before-after.wav", archive, sep="\n")


if __name__ == "__main__":
    main()
