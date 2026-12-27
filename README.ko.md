<p align="center">
  <img src="docs/assets/hero.svg" alt="SynthDive — trail 프리셋을 렌더한 파형" width="100%">
</p>

<p align="center">
  <a href="README.md">English</a> ·
  <b>한국어</b> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="README.zh-CN.md">简体中文</a>
</p>

<h3 align="center">AI가 직접 다룰 수 있는 게임 오디오 제작 엔진이자 프로그래밍 가능한 DAW</h3>

<p align="center">
  음표와 음색을 JSON으로 적으면 WAV가 나옵니다.<br>
  GUI도, API 키도, 네트워크도 필요 없습니다.
</p>

<p align="center">
  <a href="LICENSE"><img alt="License: MIT" src="docs/assets/badges/license.svg"></a>
  <img alt="Python 3.10+" src="docs/assets/badges/python.svg">
  <img alt="의존성: NumPy" src="docs/assets/badges/deps.svg">
  <img alt="오프라인 렌더" src="docs/assets/badges/render.svg">
</p>

<p align="center">
  <a href="#들어-보기">들어 보기</a> ·
  <a href="#30초-만에-소리-내기">빠른 시작</a> ·
  <a href="#에이전트에게-맡기기">에이전트에게 맡기기</a> ·
  <a href="#들어-있는-것">내장 음원</a> ·
  <a href="#codex와-openai-sound">Codex + OpenAI Sound</a> ·
  <a href="docs/reference.md">레퍼런스</a>
</p>

---

## 들어 보기

모든 음원은 이 저장소의 악보를 SynthDive로 렌더한 것입니다. 재생 버튼을 누르고 소리를 켜세요. GitHub 재생기는 음소거 상태로 시작합니다.

<table>
  <tr>
    <td width="50%" valign="top">

https://github.com/user-attachments/assets/4aff3c6f-c8bb-4d6b-87ab-b0a4cfab6790

<b>썰물의 종</b><br>
한 게임의 마을·필드·던전·전투 음악. <a href="tidebell/README.md">문서</a>
    </td>
    <td width="50%" valign="top">

https://github.com/user-attachments/assets/9f0ed749-6df7-4172-8bbb-b27f67a50016

<b>검은 성문</b><br>
혼성 합창과 관현악으로 쓴 보스전. <a href="examples/choir/BATTLE.md">문서</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">

https://github.com/user-attachments/assets/2c8b691c-5f08-4fcc-b2b3-c5ede4e24e37

<b>창가 한 자리</b><br>
피아노 한 구절을 선율과 화성으로 따로 퇴고. <a href="examples/window_seat/score.py">악보</a>
    </td>
    <td width="50%" valign="top">

https://github.com/user-attachments/assets/bb31e6bc-06cd-447c-bbd8-aa3de1dde346

<b>효과음 스타일</b><br>
여섯 동작을 카툰, 실사, SF로. <a href="examples/sfx_styles/README.md">문서</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">

https://github.com/user-attachments/assets/3145615f-bd09-46b6-86e2-1a4a781bf32f

<b>궤도 7호</b><br>
같은 SF 장비 소리를 두 가지 연출로. <a href="examples/orbit7/README.md">문서</a>
    </td>
    <td width="50%" valign="top">

https://github.com/user-attachments/assets/8360156d-6c25-43dd-a288-665c0fe32788

<b>일렉기타 세션</b><br>
태핑, 다이브밤, 풀밴드. <a href="examples/guitar">악보와 TAB</a>
    </td>
  </tr>
</table>

음원에 쓰인 녹음의 출처는 [CREDITS.md](docs/assets/demos/CREDITS.md)에 있습니다.

## 왜 SynthDive인가

코딩 에이전트는 텍스트를 읽고 씁니다. DAW는 마우스로 조작하고, 생성형 오디오 모델은 결과를 음표 단위로 고칠 수 없습니다. SynthDive는 곡 전체를 텍스트 악보 하나로 다루므로, 에이전트가 직접 쓰고, 듣는 대신 수치로 확인하고, 세 번째 마디의 한 음만 고쳐 다시 렌더할 수 있습니다.

| | GUI DAW | 생성형 오디오 모델 | SynthDive |
| --- | :---: | :---: | :---: |
| 에이전트가 직접 조작 | 어려움 | 프롬프트만 | 악보 JSON과 CLI |
| 음 하나만 고치기 | 가능 | 다시 생성 | 가능 |
| 같은 입력에서 같은 결과 | 프로젝트에 따라 다름 | 보장되지 않음 | 시드까지 고정 |
| 변경 내역을 git으로 관리 | 바이너리 프로젝트 파일 | 프롬프트뿐 | 악보 diff |
| 음원 출처 표기 | 직접 추적 | 서비스 약관에 따름 | 렌더마다 자동 판별 |
| 실행 환경 | 데스크톱 앱 | 클라우드 | 로컬, 오프라인 |

## 30초 만에 소리 내기

Python 3.10 이상이 필요합니다. 내장 음원 때문에 저장소 용량은 약 1.4GB입니다.

```sh
git clone https://github.com/zaffre001/synthdive.git
cd synthdive
python3 -m pip install -e .
```

효과음 하나와 8마디 배경음악을 렌더합니다.

```sh
synthdive sfx pickup --seed 7 -o output/item.wav
synthdive bgm trail --bars 8 -o output/trail.wav --score-out output/trail.json
```

명령은 결과를 JSON 한 줄로 돌려줍니다. 에이전트는 이 값으로 길이, 음량, 루프 경계, 출처 표기 필요 여부를 확인합니다. 아래는 일부 필드만 옮긴 것입니다.

```json
{"path": "output/trail.wav", "seconds": 19.2, "peak_dbfs": -1.0, "rms_dbfs": -18.191,
 "boundary_delta": 0.0086, "loop": true, "attribution_required": false, "score": "output/trail.json"}
```

`--score-out`으로 저장한 악보를 고쳐서 다시 렌더하면 그 부분만 달라집니다.

```sh
synthdive render output/trail.json -o output/trail-v2.wav
```

## 에이전트에게 맡기기

Codex, Claude Code처럼 셸을 쓸 수 있는 에이전트라면 저장소를 열고 아래처럼 요청하면 됩니다. 에이전트는 [AGENTS.md](AGENTS.md)와 [작곡 가이드](docs/composition/README.md)를 읽고 악보를 직접 씁니다.

```text
이 저장소의 AGENTS.md를 읽고 SynthDive로 작업해 줘.
비 오는 항구 마을의 필드 BGM을 16마디 루프로 만들고,
아이템 획득·메뉴 선택·취소 효과음 세 개를 같은 재료로 맞춰 줘.
악보와 결정 기록은 audio/ 아래에 남겨 줘.
```

에이전트용으로 준비된 것들입니다.

- **작곡 가이드**: [선율과 코드 진행 직접 쓰기](docs/composition/melody.md), [장면별 음악 관습](docs/composition/scenes.md), [프로젝트별 오디오 가이드](docs/composition/project-audio.md)
- **피드백 기록 양식**: 듣고 고친 내용을 악보 옆에 남겨 다음 작업에 이어 쓰는 [절차](docs/composition/feedback.md)
- **기계가 읽는 출력**: 성공은 stdout의 JSON 한 줄, 실패는 종료 코드 1과 stderr의 JSON 오류
- **목록 조회**: `synthdive list`가 음색, 프리셋, 주법, 음역, 출처를 JSON으로 반환

## 악보가 곧 프로젝트 파일

악보는 이벤트의 배열입니다. 표준 입력으로 바로 렌더할 수 있습니다.

```sh
synthdive render - -o output/spark.wav <<'JSON'
{
  "kind": "sfx", "length": 0.5, "seed": 42, "peak_db": -3,
  "events": [
    {"voice": "triangle", "pitch": 320, "end_pitch": 960, "duration": 0.12},
    {"voice": "bell", "at": 0.08, "pitch": "E6", "duration": 0.42, "gain": 0.45, "pan": 0.2}
  ]
}
JSON
```

Python에서는 프리셋을 불러와 원하는 이벤트만 고칩니다.

```python
from synthdive import preset, render

score = preset("pursuit", seed=17, bpm=126, bars=8)
for event in score["events"]:
    if event["voice"] == "hat":
        event["gain"] *= 0.5
print(render(score, "output/chase.wav"))
```

DAW에서 하던 일을 같은 악보 안에서 합니다.

| DAW에서 하던 일 | SynthDive에서 |
| --- | --- |
| 트랙에 악기 겹치기, 건반 분할 | [파트 프리셋](docs/reference.md#파트-프리셋)의 레이어, 음역, 벨로시티 범위 |
| 인서트 이펙트 | [파트 이펙트](docs/reference.md#파트-이펙트)와 기타 페달 14종 |
| 샘플 자르기, 조율, 타임스트레치 | [WAV 샘플러](docs/reference.md#wav-샘플러)의 `classic` · `loop` · `stretch` 모드 |
| 루프를 곡의 키와 BPM에 맞추기 | `synthdive sample loop.wav --key Am --bpm 100` |
| 마이크 녹음 | `synthdive record --seconds 3` (FFmpeg 필요) |
| 마스터 레벨 | `peak_db`, `soft_clip`, `room` |

## 들어 있는 것

`synthdive list` 기준입니다. 전부 설치만 하면 바로 쓸 수 있습니다.

| 음색 | 배경음악 프리셋 | 효과음 프리셋 | 생활 녹음 | 내장 파트 |
| :---: | :---: | :---: | :---: | :---: |
| **154** | **30** | **122** | **46** | **18** |

<details>
<summary><b>악기와 주법 살펴보기</b></summary>

| 분류 | 내용 |
| --- | --- |
| 일렉기타 | 피킹, 고스트 노트, 파워코드, 벤딩, 팜뮤트, 트레몰로 피킹, 슬라이드, 피킹 하모닉스, 투핸드 태핑, 트레몰로 암과 다이브밤, [풀밴드 세션](docs/reference.md#일렉기타-풀밴드-세션-재현) |
| 베이스 | 핑거, 피크, 슬랩, 팝핑, 고스트 노트, 해머온, 풀오프 |
| 현악 | 레가토, 스타카토, 트레몰로, 비브라토, 피치카토, 스피카토, 독주와 섹션 |
| 관악 | 금관과 목관, 레가토, 플러터 텅잉 |
| 건반과 말렛 | 피아노 페달·릴리즈·글리산도, 하프 글리산도·아르페지오·하모닉스, 마림바 롤과 데드 스트로크 |
| 합창과 보컬 | 성부별 혼성 합창(pp, messa di voce, forte), 모음별 발성, 보컬찹 |
| FM 신스 | Yamaha DX7 베이스·일렉피아노·브라스, TX81Z 베이스와 드럼, Lately Bass 재현판 |
| 타악 | 드럼 키트 19개 피스, 팀파니, 콘서트 베이스 드럼, 콩가·봉고·카혼, 팀발레스, 탬버린, 셰이커, 윈드차임 |
| 생활 녹음 | 문, 스위치, 열쇠, 서랍 등 [foley](docs/reference.md#생활-녹음-foley) 46종과 노이즈로 만드는 바람·파도 |
| 효과음 스타일 | 같은 동작을 카툰, 실사, SF 세 가지 질감으로 |

악기별 사용법과 데모 명령은 [레퍼런스](docs/reference.md)에 있습니다.

</details>

## Codex와 OpenAI Sound

Sound가 연결된 Codex에서는 SynthDive가 생성한 녹음을 연주할 수 있는 악기로 만듭니다. 말로 요청하면 됩니다.

```text
OpenAI Sound로 칼림바 E4를 약·중·강으로 두 번씩 따로 생성해서 SynthDive로 연주해 줘.
```

에이전트가 테이크 계획을 세우고, Sound로 하나씩 생성한 뒤, 저장한 WAV로 샘플러 악보를 만듭니다.

```sh
synthdive sound plan examples/sound_layers/kalimba.json -o output/kalimba/plan.json
# Codex가 계획의 테이크를 Sound로 하나씩 생성해 WAV로 저장
synthdive sound build output/kalimba/plan.json -o output/kalimba/score.json > output/kalimba/report.json
synthdive render output/kalimba/score.json -o output/kalimba/preview.wav
```

- **멀티샘플**: 벨로시티 레이어, 라운드 로빈, 주법을 각각 따로 생성한 테이크로 구성합니다. SynthDive가 테이크마다 음정을 실측해 조율과 음량을 보정하고, 무음이거나 음정이 불안정하거나 중복된 테이크를 제외한 뒤 건반에 배정합니다.
- **선율 시드**: 짧은 생성 독주에서 음과 타이밍을 뽑아 다른 악기로 주제를 이어 갑니다. [언덕 위 간이역 예제](examples/sound_seed/README.md)를 참고하세요.
- **필요한 것**: Sound는 Codex의 기능이며 OpenAI 계정과 요금제가 필요합니다. `synthdive sound` 명령은 오프라인으로 실행됩니다. 요청 목록을 쓰고 저장된 WAV를 읽을 뿐, Sound에 직접 접속하지 않습니다.
- **권리 확인**: 생성한 음원의 이용 조건은 OpenAI의 약관을 따릅니다. [직접 불러온 파일의 라이선스](docs/reference.md#음원-라이선스와-크레딧)는 SynthDive가 판별하지 않습니다.

전체 절차는 [OpenAI Sound와 SynthDive로 게임 음악 만들기](docs/composition/openai-sound.md)와 [칼림바, 팜뮤트 기타, 피치카토 첼로 예제](examples/sound_layers/README.md)에 있습니다.

Splice Sounds의 샘플을 프로젝트별로 등록하고 검증하는 Codex 스킬도 선택해서 설치할 수 있습니다.

```sh
synthdive skill install splice
```

## 라이선스와 크레딧

- **코드와 문서**: [MIT](LICENSE)
- **결과물**: 렌더한 WAV와 직접 쓴 악보는 만든 사람의 것입니다. 상업 게임에 넣어 배포할 수 있습니다.
- **내장 음원**: 원저작자의 CC0 또는 CC BY 라이선스를 따릅니다. 비상업, 동일조건, 변경금지 조건이 붙은 음원은 없습니다.

CC BY 녹음을 쓴 렌더는 보고서의 `attribution_required`가 `true`가 되고, WAV 옆에 표기 문구를 담은 `.credits.txt`가 생깁니다. 여러 파일의 크레딧은 `synthdive credits`로 합칩니다. 전체 출처는 [CREDITS.txt](synthdive/banks/CREDITS.txt)에 있습니다.

## 문서

| 문서 | 내용 |
| --- | --- |
| [레퍼런스](docs/reference.md) | 모든 음색, 주법, 프리셋, 샘플러, 악보 규칙 |
| [작곡 가이드](docs/composition/README.md) | 에이전트가 곡을 의뢰받았을 때의 작업 순서 |
| [AGENTS.md](AGENTS.md) | 에이전트가 이 저장소에서 지킬 규칙 |

```sh
python3 -m unittest discover -s tests
```
