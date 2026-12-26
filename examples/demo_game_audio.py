"""Demo script: generates a Game SFX pack, seamless looping Game BGM, and a custom hybrid synth patch."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))

from synthdive import PatchBuilder, SynthDiveEngine, build_sfx_project, compose_game_bgm  # noqa: E402


def main() -> None:
    out_dir = ROOT / "output" / "demo"
    out_dir.mkdir(parents=True, exist_ok=True)
    engine = SynthDiveEngine()

    print("=== 1. Generating Game SFX Pack ===")
    for sfx in ("laser", "explosion", "sword_slash", "magic_cast", "coin_pickup", "ui_confirm"):
        res = engine.render(build_sfx_project(sfx, intensity=0.85), out_dir / f"sfx_{sfx}.wav")
        a = res.analysis
        print(
            f"  [{sfx:12s}] {res.elapsed_ms:6.1f} ms | dur={a['duration_sec']:.2f}s "
            f"| LUFS={a['integrated_lufs']:.1f} | centroid={a['spectral_centroid_hz']:.0f}Hz -> {res.output_path}"
        )

    print("\n=== 2. Composing Seamless-Looping Game BGM ===")
    for style, key in (("cyberpunk_action", "D"), ("fantasy_rpg_town", "F"), ("epic_boss_battle", "E")):
        spec = compose_game_bgm(style=style, key=key, bars=8, loop_seamless=True)
        res = engine.render(spec, out_dir / f"bgm_{style}.wav")
        a = res.analysis
        print(
            f"  [{style:18s}] {res.elapsed_ms:6.1f} ms | dur={a['duration_sec']:.2f}s "
            f"| LUFS={a['integrated_lufs']:.1f} | loop_jump={a['loop_boundary_jump_db']:.1f}dB -> {res.output_path}"
        )

    print("\n=== 3. Auditing Custom Serum+Omnisphere Hybrid Patch ===")
    patch = (
        PatchBuilder("StarlightNebula", "pad")
        .osc_a(wavetable="vocal_formant", wt_pos=0.35, warp_mode="bend_pm", warp_amount=0.3, unison_voices=6, unison_detune=0.22)
        .granular(soundsource="choir_pad", mode="granular", grain_size_ms=130.0, density=20.0, reverse_prob=0.25, level=0.8)
        .filter(filter_type="lp24", cutoff_hz=3200.0, resonance=0.18)
        .lfo_1(shape="sine", rate_hz=0.2)
        .mod("lfo1", "osc_a_wt_pos", 0.35)
        .mod("lfo1", "granular_pos", 0.3)
        .add_fx("reverb", size=0.92, damping=0.3, mix=0.48, shimmer=0.45)
        .build()
    )
    res = engine.audition_patch(out_dir / "custom_starlight_nebula.wav", patch=patch)
    print(f"  [StarlightNebula   ] {res.elapsed_ms:6.1f} ms | width={res.analysis['stereo_width']:.2f} -> {res.output_path}")


if __name__ == "__main__":
    main()
