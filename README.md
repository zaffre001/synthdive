# SynthDive — Sound Engine for AI Agents

**SynthDive**는 AI 에이전트가 게임용 효과음(SFX)과 인스트루멘탈 배경음악(BGM)을 직접 사운드 디자인·작곡·샘플링·믹싱·청음분석(closed-loop)할 수 있도록 만든 **Rust DSP 코어 + Python SDK / CLI / MCP 서버 / Web Preview Studio** 오디오 엔진입니다.

---

## 주요 기능

### 1. 자체 Rust 네이티브 가상악기 DSP 엔진 (`crates/synthdive-core`)
외부 상용 VST 의존 없이 100% 자체 코드로 구현된 고성능 오디오 엔진:
- **Serum 스타일 Wavetable 엔진 (`Osc A` + `Osc B`)**:
  - 64-frame × 512-sample 보간 웨이브테이블 10종 내장 (`basic_shapes`, `analog_warm`, `reese_growl`, `vocal_formant`, `digital_fm`, `acid_squelch`, `bell_harmonics`, `monster_wobble`, `organ_drawbar`, `strings_ensemble`)
  - 10종 Warp 모드 (`bend_plus`, `bend_minus`, `bend_pm`, `sync`, `pwm`, `fm_from_b`, `am_from_b`, `quantize`, `mirror`)
  - 최대 16-voice 스테레오 Unison (detune, blend, stereo spread, phase randomization)
- **Omnisphere 스타일 Granular & Multi-Layer Sampler 엔진**:
  - 로컬 WAV 샘플(Splice / Freesound) 또는 6종 내장 프로시저럴 사운드소스(`choir_pad`, `glass_harp`, `bowed_metal`, `crystal_bell`, `ethereal_strings`, `dark_drone`)
  - `granular`(최대 32 동시 그레인, density, grain size, spray, pitch jitter, reverse grain), `sampler`, `slice` 모드 지원
- **Sub + Multi-Color Noise + 2-Op FM**:
  - PolyBLEP 안티앨리어싱 Sub, White/Pink/Brown/Metallic(808)/Crackle/Breath 노이즈, 피드백 FM 오퍼레이터
- **멀티모드 필터 & 모둘레이션 매트릭스**:
  - Zero-Delay Feedback SVF (LP12/24, HP12/24, BP12, Notch), 4-pole Moog Ladder, Comb, 5-Vowel Formant 필터
  - 3 Envelopes(DADSR) + 3 Tempo-Sync LFOs + 4 Macros + 자유 라우팅 Mod Matrix
- **스튜디오 FX 랙 & 믹서**:
  - Hyper/Dimension, 6모드 Distortion(Soft/Hard/Tube/Fold/Rectify/Bitcrush), Phaser, Chorus, 3-Band Biquad EQ, Tempo-Sync Ping-Pong Delay, **Omnisphere 스타일 +12st Shimmer Reverb**, Compressor, True-Peak Limiter
  - 멀티트랙 시퀀서, 파라미터 오토메이션, 사이드체인 덕킹, **게임 BGM용 Seamless Loop Tail-Wrapping**, LUFS 라우드니스 노멀라이제이션
- **AI 청음 피드백 루프 (`analyzer.rs`)**:
  - Peak/RMS dBFS, Integrated LUFS, 7-Band 주파수 에너지, Spectral Centroid/Rolloff/Flatness, 스테레오 위상 상관/폭, 루프 경계 클릭 진단

### 2. Splice 로컬 연동 & Freesound API 샘플링 (`python/synthdive/samples`)
- **Splice Local Indexer**: macOS/Windows/Linux의 로컬 Splice 폴더(`~/Splice/sounds` 등)와 `sounds.db` 메타데이터를 자동 스캔·파싱(BPM, Key, 악기, 루프/원샷, 팩 이름)하여 통합 SQLite 카탈로그로 인덱싱
- **Freesound API v2 Adapter**: `FREESOUND_API_KEY` 설정 시 CC0/라이선스 필터 검색, HQ 프리뷰 다운로드, 44.1kHz WAV 자동 변환 및 카탈로그 등록
- **샘플링 연산 (`sampler_ops.py`)**: 에너지 플럭스 기반 트랜지언트 자동 슬라이싱(Chop), 리듬 시퀀스 트랙 생성, 임의의 샘플을 Omnisphere 스타일 연주 가능한 Granular 신스로 변환

### 3. AI 에이전트 인터페이스 (MCP + Python SDK + CLI + Web UI)
- **MCP 서버 (JSON-RPC 2.0 over stdio)**: 12개 도구 노출 (`list_sound_assets`, `get_preset_spec`, `render_project`, `generate_game_sfx`, `compose_game_bgm`, `audition_patch`, `analyze_audio`, `index_splice_library`, `search_local_samples`, `search_freesound`, `download_freesound_sample`, `sample_to_instrument`)
- **Python SDK & CLI**: `synthdive sfx`, `synthdive bgm`, `synthdive render`, `synthdive samples`, `synthdive analyze`, `synthdive mcp`, `synthdive ui`
- **Web Preview Studio UI**: 파형 캔버스, 즉시 오디오 재생, 7-Band 스펙트럼/LUFS 미터, JSON 패치 라이브 편집기, Splice 샘플 브라우저

---

## 빠른 시작 (Quick Start)

### 1. Rust DSP 코어 빌드
```bash
cargo build --release
```

### 2. Python 패키지 실행 (설치 또는 `PYTHONPATH=python`)
```bash
# Editable 설치 (선택)
pip install -e ./python

# 또는 바로 실행
PYTHONPATH=python python3 -m synthdive.cli presets
```

### 3. CLI 사용 예시
```bash
# 게임 SFX 생성 (3개 베리에이션)
PYTHONPATH=python python3 -m synthdive.cli sfx laser -o output/laser.wav --variations 3 --intensity 0.85
PYTHONPATH=python python3 -m synthdive.cli sfx explosion -o output/explosion.ogg

# 심리스 루핑 게임 BGM 작곡 및 렌더링
PYTHONPATH=python python3 -m synthdive.cli bgm cyberpunk_action -o output/cyber_bgm.wav --key D --bpm 128 --bars 8

# 로컬 Splice 라이브러리 인덱싱 및 검색
PYTHONPATH=python python3 -m synthdive.cli samples index --dir ~/Splice/sounds
PYTHONPATH=python python3 -m synthdive.cli samples search "kick" --bpm-min 120 --bpm-max 135

# Freesound 검색 & 다운로드 (환경변수 FREESOUND_API_KEY 필요)
export FREESOUND_API_KEY="your_token_here"
PYTHONPATH=python python3 -m synthdive.cli samples freesound-search "sci-fi impact"
PYTHONPATH=python python3 -m synthdive.cli samples freesound-get 123456

# 경량 Web Preview Studio UI 실행
PYTHONPATH=python python3 -m synthdive.cli ui --port 8765
```

### 4. MCP 서버 설정 (Antigravity / Claude Desktop / Cursor)
```json
{
  "mcpServers": {
    "synthdive": {
      "command": "python3",
      "args": ["-m", "synthdive.mcp_server"],
      "env": {
        "PYTHONPATH": "/Users/zaffre/projects/synthdive/python",
        "SYNTHDIVE_DSP_BIN": "/Users/zaffre/projects/synthdive/target/release/synthdive-dsp",
        "SYNTHDIVE_SPLICE_DIR": "/Users/zaffre/Splice/sounds",
        "FREESOUND_API_KEY": ""
      }
    }
  }
}
```

### 5. 테스트 및 데모 실행
```bash
# Rust DSP 단위 테스트
cargo test --workspace

# Python + Splice + Sampler + MCP + Web UI 통합 테스트
python3 -m unittest tests/test_synthdive.py -v

# 데모 게임 SFX & BGM 렌더링
python3 examples/demo_game_audio.py
```
