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
  에이전트가 악보를 JSON으로 쓰면 SynthDive가 WAV로 렌더합니다.<br>
  로컬에서 오프라인으로 실행되며 API 키가 필요 없습니다.
</p>

<p align="center">
  <a href="LICENSE"><img alt="License: MIT" src="docs/assets/badges/license.svg"></a>
  <img alt="Python 3.10+" src="docs/assets/badges/python.svg">
  <img alt="의존성: NumPy" src="docs/assets/badges/deps.svg">
  <img alt="오프라인 렌더" src="docs/assets/badges/render.svg">
</p>

<p align="center">
  <a href="#들어-보기">들어 보기</a> ·
  <a href="#빠른-시작">빠른 시작</a> ·
  <a href="#에이전트에게-맡기기">에이전트에게 맡기기</a> ·
  <a href="#내장-음원">내장 음원</a> ·
  <a href="#codex와-openai-sound">Codex + OpenAI Sound</a> ·
  <a href="docs/reference.md">레퍼런스</a>
</p>

---

SynthDive는 AI가 사용하는 DAW입니다. 코딩 에이전트에게 프롬프트만으로 음악을 요청하면 품질이 낮은 음원이 나옵니다. 생성형 오디오 모델을 쓰면 템포가 어긋나는 구간이 생기거나, 결과에서 음 하나하나를 고치기 어렵습니다. SynthDive는 이 문제를 해결하기 위해 만든 에이전트용 게임 오디오 제작 엔진이자 프로그래밍 가능한 DAW입니다. 에이전트가 직접 악보를 쓰고, 결과를 수치로 분석하고, 원하는 부분만 수정할 수 있습니다.

## 들어 보기

SynthDive로 만든 음악과 효과음을 먼저 들어 보세요. 아래 음원은 모두 이 저장소에 있는 악보를 그대로 렌더한 것입니다. GitHub 재생기는 음소거 상태로 시작하므로, 재생한 뒤 소리를 켜 주세요.

<table>
  <tr>
    <td width="50%" valign="top">

https://github.com/user-attachments/assets/4aff3c6f-c8bb-4d6b-87ab-b0a4cfab6790

<b>썰물의 종</b><br>
게임 한 편에 들어가는 마을, 필드, 던전, 전투 음악을 이어서 들려줍니다. <a href="tidebell/README.md">제작 문서 보기</a>
    </td>
    <td width="50%" valign="top">

https://github.com/user-attachments/assets/9f0ed749-6df7-4172-8bbb-b27f67a50016

<b>검은 성문</b><br>
혼성 합창과 관현악으로 쓴 보스전 음악입니다. <a href="examples/choir/BATTLE.md">제작 문서 보기</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">

https://github.com/user-attachments/assets/2c8b691c-5f08-4fcc-b2b3-c5ede4e24e37

<b>창가 한 자리</b><br>
피아노 한 구절의 선율과 화성을 따로 다듬어 완성한 곡입니다. <a href="examples/window_seat/score.py">악보 보기</a>
    </td>
    <td width="50%" valign="top">

https://github.com/user-attachments/assets/bb31e6bc-06cd-447c-bbd8-aa3de1dde346

<b>효과음 스타일</b><br>
같은 여섯 가지 동작을 카툰, 실사, SF 질감으로 각각 만들었습니다. <a href="examples/sfx_styles/README.md">제작 문서 보기</a>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">

https://github.com/user-attachments/assets/3145615f-bd09-46b6-86e2-1a4a781bf32f

<b>궤도 7호</b><br>
같은 SF 장비의 소리를 두 가지 연출로 만들어 비교합니다. <a href="examples/orbit7/README.md">제작 문서 보기</a>
    </td>
    <td width="50%" valign="top">

https://github.com/user-attachments/assets/8360156d-6c25-43dd-a288-665c0fe32788

<b>일렉기타 세션</b><br>
태핑과 트레몰로 암 주법이 들어간 기타 솔로를 풀밴드 반주와 함께 연주합니다. <a href="examples/guitar">악보와 TAB 보기</a>
    </td>
  </tr>
</table>

이 음원들에 사용된 녹음의 출처는 [CREDITS.md](docs/assets/demos/CREDITS.md)에서 확인할 수 있습니다.

## 기존 방법과 무엇이 다른가

에이전트로 게임 오디오를 만드는 방법은 크게 세 가지입니다. GUI DAW를 조작하게 하거나, 생성형 오디오 모델에 맡기거나, SynthDive로 악보를 쓰게 하는 것입니다. 세 방법은 다음과 같이 다릅니다.

| | GUI DAW | 생성형 오디오 모델 | SynthDive |
| --- | :---: | :---: | :---: |
| 에이전트가 다루는 방식 | 화면 조작이 필요함 | 프롬프트만 가능 | 악보 JSON과 CLI |
| 음 하나만 수정 | 가능 | 전체를 다시 생성 | 가능 |
| 같은 입력에 같은 결과 | 프로젝트 설정에 따라 다름 | 보장되지 않음 | 시드가 같으면 항상 같음 |
| git으로 변경 이력 관리 | 프로젝트 파일이 바이너리 | 프롬프트만 남음 | 악보의 diff로 확인 |
| 음원 출처 표기 | 직접 추적해야 함 | 서비스 약관을 따름 | 렌더할 때마다 자동 판별 |
| 실행 환경 | 데스크톱 앱 | 클라우드 | 로컬, 오프라인 |

## 빠른 시작

가장 빠른 방법은 에이전트에게 설치를 맡기는 것입니다. Codex나 Claude Code처럼 셸을 실행할 수 있는 에이전트에 아래 한 줄을 붙여 넣으세요.

```text
https://raw.githubusercontent.com/zaffre001/synthdive/main/INSTALL.md 를 읽고 그대로 따라서 SynthDive를 설치해 줘.
```

에이전트는 [INSTALL.md](INSTALL.md)의 절차에 따라 저장소를 받고, 가상 환경에 설치하고, 효과음 하나를 렌더해 설치를 확인한 뒤 설치 위치와 사용법을 알려 줍니다.

직접 설치하려면 아래 순서를 따르세요. SynthDive는 Python 3.10 이상에서 실행되며, 필요한 패키지는 NumPy뿐입니다. 악기 녹음이 함께 들어 있어 약 1.5GB를 내려받으며, 설치 후에는 디스크를 약 3GB 사용합니다. 먼저 저장소를 받아 설치합니다.

```sh
git clone https://github.com/zaffre001/synthdive.git
cd synthdive
python3 -m pip install -e .
```

PyPI에서 설치할 수도 있습니다. 이 방법은 1MB가 안 되는 엔진만 설치하며, 합성 음색은 바로 쓸 수 있습니다. 두 번째 명령은 약 1.5GB인 악기 녹음을 내려받습니다. 덜 받으려면 이 명령을 생략하고 렌더 명령에 `--fetch`를 붙이세요. 그 렌더에 필요한 녹음만 내려받습니다.

```sh
pip install synthdive
synthdive banks install --all
```

가이드와 예제는 PyPI 패키지에 들어 있지 않습니다. 이 저장소에서 읽으세요.

설치가 끝나면 효과음 하나와 8마디 길이의 배경음악을 만들어 봅니다.

```sh
synthdive sfx pickup --seed 7 -o output/item.wav
synthdive bgm trail --bars 8 -o output/trail.wav --score-out output/trail.json
```

렌더가 끝나면 결과 정보가 JSON 한 줄로 출력됩니다. 에이전트는 이 출력을 보고 길이와 음량이 맞는지, 루프가 매끄럽게 이어지는지, 출처 표기가 필요한지를 확인합니다. 아래는 `trail`을 렌더했을 때의 출력에서 주요 항목만 추린 것입니다.

```json
{"path": "output/trail.wav", "seconds": 19.2, "peak_dbfs": -1.0, "rms_dbfs": -18.191,
 "boundary_delta": 0.0086, "loop": true, "attribution_required": false, "score": "output/trail.json"}
```

`--score-out` 옵션을 주면 렌더에 쓰인 악보가 JSON 파일로 저장됩니다. 이 파일에서 원하는 음만 고친 뒤 다시 렌더하면, 고친 부분만 달라진 음원을 얻을 수 있습니다.

```sh
synthdive render output/trail.json -o output/trail-v2.wav
```

### 업데이트

에이전트에게 맡기려면 아래 한 줄을 붙여 넣으세요.

```text
https://raw.githubusercontent.com/zaffre001/synthdive/main/INSTALL.md 를 읽고 SynthDive를 업데이트해 줘.
```

직접 업데이트하려면 설치한 방법에 맞는 명령을 실행하세요. 저장소를 받아 설치했다면 그 폴더에서 실행합니다.

```sh
git pull --ff-only
```

PyPI에서 설치했다면 아래 명령을 실행합니다. 두 번째 명령은 없거나 바뀐 녹음만 내려받습니다. 렌더할 때 `--fetch`를 쓴다면 생략하세요.

```sh
pip install --upgrade synthdive
synthdive banks install --all
```

특정 버전 태그를 받아 설치했다면 [INSTALL.md의 업데이트 절차](INSTALL.md#updating-and-removing)를 따르세요.

## 에이전트에게 맡기기

SynthDive는 사람이 명령을 직접 입력하기보다 에이전트에게 맡겨 쓰도록 만들었습니다. Codex나 Claude Code처럼 셸을 실행할 수 있는 에이전트에서 이 저장소를 열고, 만들고 싶은 소리를 말로 요청하면 됩니다. 예를 들면 다음과 같습니다.

```text
이 저장소의 AGENTS.md를 읽고 SynthDive로 작업해 줘.
비 오는 항구 마을에 어울리는 필드 BGM을 16마디 루프로 만들어 줘.
아이템 획득, 메뉴 선택, 취소 효과음도 BGM과 어울리는 음색으로 하나씩 만들어 줘.
악보와 작업 기록은 audio/ 폴더에 남겨 줘.
```

요청을 받은 에이전트는 [AGENTS.md](AGENTS.md)와 [작곡 가이드](docs/composition/README.md)를 읽고 악보를 직접 씁니다. 에이전트가 작업하는 데 필요한 자료는 저장소에 함께 들어 있습니다.

- **작곡 가이드**: [선율과 코드 진행을 직접 쓰는 방법](docs/composition/melody.md), [장면별 음악 관습](docs/composition/scenes.md), [게임 한 편의 소리를 일관되게 만드는 방법](docs/composition/project-audio.md)을 설명합니다.
- **피드백 기록**: 듣고 고친 내용을 악보 옆에 남겨 두면 다음 작업에서 이어서 쓸 수 있습니다. 기록하는 방법은 [피드백 절차](docs/composition/feedback.md)에 있습니다.
- **JSON 출력**: 명령이 성공하면 결과를 표준 출력에 JSON 한 줄로 내보내고, 실패하면 종료 코드 1과 함께 표준 오류에 JSON 오류를 내보냅니다. 그래서 에이전트가 결과를 바로 읽고 다음 작업을 정할 수 있습니다.
- **음색 목록**: `synthdive list`를 실행하면 사용할 수 있는 음색, 프리셋, 주법, 음역, 출처를 JSON으로 확인할 수 있습니다.

어느 프로젝트에서든 에이전트가 스스로 SynthDive를 찾아 쓰게 하려면 SynthDive 스킬을 설치하세요. 스킬은 에이전트에게 SynthDive를 언제 쓰는지, 어디에서 찾는지, 렌더 결과를 어떻게 확인하는지를 알려 줍니다. SynthDive가 아직 설치되어 있지 않으면 에이전트가 설치하기 전에 먼저 물어봅니다. 아래 명령은 Claude Code, Codex, Cursor 등 선택한 에이전트에 스킬을 설치합니다.

```sh
npx skills add https://github.com/zaffre001/synthdive/tree/main/skills/synthdive
```

Claude Code에서는 플러그인으로도 설치할 수 있습니다.

```text
/plugin marketplace add https://raw.githubusercontent.com/zaffre001/synthdive/main/.claude-plugin/marketplace.json
/plugin install synthdive@synthdive
```

두 방법 모두 스킬 폴더만 내려받습니다. 두 명령에 짧은 형식인 `zaffre001/synthdive`를 써도 설치되지만, 이 경우 약 1.5GB인 저장소 전체를 내려받습니다.

## 악보를 직접 다루기

SynthDive에서는 악보가 곧 프로젝트 파일입니다. 악보는 언제 어떤 음색으로 어떤 음을 낼지를 이벤트로 나열한 JSON입니다. 아래처럼 파일을 만들지 않고 표준 입력으로 넘겨서 바로 렌더할 수도 있습니다.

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

Python에서도 같은 작업을 할 수 있습니다. 다음은 `pursuit` 프리셋을 불러온 뒤 하이햇 소리만 절반으로 줄여 렌더하는 예입니다.

```python
from synthdive import preset, render

score = preset("pursuit", seed=17, bpm=126, bars=8)
for event in score["events"]:
    if event["voice"] == "hat":
        event["gain"] *= 0.5
print(render(score, "output/chase.wav"))
```

DAW에서 마우스로 하던 작업은 SynthDive에서 악보의 필드나 명령으로 처리합니다. 자주 쓰는 작업은 다음과 같이 대응됩니다.

| DAW에서 하는 작업 | SynthDive에서 하는 방법 |
| --- | --- |
| 한 트랙에 여러 악기를 겹치거나 건반을 나누기 | [파트 프리셋](docs/reference.md#파트-프리셋)에서 레이어마다 음역과 벨로시티 범위를 지정합니다 |
| 이펙트 걸기 | [파트 이펙트](docs/reference.md#파트-이펙트)와 기타 페달 14종을 사용합니다 |
| 샘플을 자르고 조율하고 길이 늘이기 | [WAV 샘플러](docs/reference.md#wav-샘플러)의 `classic`, `loop`, `stretch` 모드를 사용합니다 |
| 루프를 곡의 키와 BPM에 맞추기 | `synthdive sample loop.wav --key Am --bpm 100`을 실행합니다 |
| 마이크로 녹음하기 | `synthdive record --seconds 3`을 실행합니다. FFmpeg가 필요합니다 |
| 전체 음량과 잔향 조절하기 | 악보의 `peak_db`, `soft_clip`, `room` 값을 바꿉니다 |

악보는 사람이 읽는 오선보로도 내보낼 수 있습니다. `engrave` 명령은 악보 JSON을 [GNU LilyPond](https://lilypond.org) 소스로 바꾸고, LilyPond가 설치되어 있으면 PDF까지 만듭니다. 연주자에게 악보를 건네거나 편곡을 눈으로 검토할 때 사용합니다. 박자표와 조, 구간 이름을 지정하는 방법은 [레퍼런스](docs/reference.md#사람이-읽는-악보로-내보내기)에 있습니다.

```sh
synthdive engrave output/trail.json --key Am --title "Trail" -o output/trail.pdf
```

DAW에서 이어서 작업할 수도 있습니다. `daw` 명령은 악보를 MIDI 파일, 트랙별 스템 WAV, 기준 믹스로 내보냅니다. 이 폴더는 어느 DAW에서나 열립니다. `--daw`로 Ableton Live, Logic Pro, GarageBand, FL Studio, REAPER, Cubase, Studio One, Bitwig Studio, Pro Tools 중 하나를 지정하면 그 DAW에서 불러오는 순서도 함께 알려 줍니다. 에이전트가 이 과정을 명령 한 번으로 처리하게 하려면 `synthdive skill install daw`로 Codex 스킬을 설치합니다. 자세한 내용은 [DAW로 내보내기](docs/reference.md#daw로-내보내기)에 있습니다.

```sh
synthdive daw output/trail.json -o output/trail-daw --daw ableton
```

## 내장 음원

SynthDive에는 악기 녹음과 합성 음색이 함께 들어 있어, 설치만 하면 별도의 음원 없이 바로 곡을 만들 수 있습니다. 아래 수치는 `synthdive list`로 확인한 것입니다.

| 음색 | 배경음악 프리셋 | 효과음 프리셋 | 생활 녹음 | 내장 파트 |
| :---: | :---: | :---: | :---: | :---: |
| **154** | **36** | **122** | **46** | **18** |

<details>
<summary><b>내장 악기와 주법 전체 보기</b></summary>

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
| 효과음 스타일 | 같은 동작을 카툰, 실사, SF 세 가지 질감으로 만드는 프리셋 |

악기마다 쓰는 방법과 데모 명령은 [레퍼런스](docs/reference.md)에서 확인할 수 있습니다.

</details>

## Codex와 OpenAI Sound

Codex에 OpenAI Sound가 연결되어 있으면, Sound로 생성한 녹음을 SynthDive에서 연주할 수 있는 악기로 만들 수 있습니다. 내장 음원에 없는 악기가 필요할 때 유용합니다. Codex에 아래처럼 요청하세요.

```text
OpenAI Sound로 칼림바 E4를 약·중·강으로 두 번씩 따로 생성해서 SynthDive로 연주해 줘.
```

요청을 받은 에이전트는 세 단계로 작업합니다. 먼저 어떤 음을 몇 번 생성할지 계획을 세우고, 계획에 따라 Sound로 녹음을 하나씩 생성한 다음, 저장한 WAV를 분석해 연주할 수 있는 악보로 만듭니다.

```sh
synthdive sound plan examples/sound_layers/kalimba.json -o output/kalimba/plan.json
# 이 단계에서 Codex가 계획에 적힌 녹음을 Sound로 하나씩 생성해 WAV로 저장합니다
synthdive sound build output/kalimba/plan.json -o output/kalimba/score.json > output/kalimba/report.json
synthdive render output/kalimba/score.json -o output/kalimba/preview.wav
```

이 방식으로 할 수 있는 일과 알아 둘 점은 다음과 같습니다.

- **멀티샘플 악기 만들기**: 같은 음을 세기와 주법을 바꿔 여러 번 생성해 두면, 연주할 때 벨로시티에 맞는 녹음이 선택되고 같은 음을 반복해도 녹음이 번갈아 재생됩니다. SynthDive는 녹음마다 음정을 측정해 조율과 음량을 맞추고, 소리가 없거나 음정이 불안정하거나 중복된 녹음은 제외합니다.
- **생성한 선율을 편곡하기**: Sound가 만든 짧은 독주에서 음과 박자를 뽑아내면 그 선율을 다른 악기로 편곡할 수 있습니다. [언덕 위 간이역 예제](examples/sound_seed/README.md)에서 과정을 확인할 수 있습니다.
- **필요한 계정**: Sound는 Codex의 기능이므로 OpenAI 계정과 요금제가 필요합니다. `synthdive sound` 명령 자체는 오프라인으로 실행됩니다. 요청 목록을 만들고 저장된 WAV를 읽기만 하며, Sound에 직접 접속하지 않습니다.
- **이용 조건**: Sound로 생성한 음원은 OpenAI의 약관에 따라 사용해야 합니다. SynthDive는 내장 음원의 출처만 판별하므로, [직접 불러온 파일의 라이선스](docs/reference.md#음원-라이선스와-크레딧)는 사용자가 확인해야 합니다.

자세한 절차는 [OpenAI Sound와 SynthDive로 게임 음악 만들기](docs/composition/openai-sound.md) 가이드에 있고, [칼림바, 팜뮤트 기타, 피치카토 첼로 예제](examples/sound_layers/README.md)로 직접 따라 해 볼 수 있습니다.

Splice Sounds에서 받은 샘플을 쓰는 경우에는 샘플과 라이선스 증명서를 프로젝트별로 등록하고 검증해 주는 Codex 스킬을 추가로 설치할 수 있습니다.

```sh
synthdive skill install splice
```

## 라이선스와 크레딧

SynthDive의 코드와 문서는 [MIT 라이선스](LICENSE)로 공개되어 있습니다. 결과물과 내장 음원에는 다음 조건이 적용됩니다.

- **결과물**: SynthDive로 렌더한 WAV와 직접 쓴 악보는 만든 사람의 것입니다. 상업용 게임에 넣어 배포해도 됩니다.
- **내장 음원**: 내장 녹음은 MIT 라이선스가 아니라 원저작자가 정한 CC0 또는 CC BY 라이선스를 따릅니다. 비상업, 동일조건변경허락, 변경금지 조건이 붙은 녹음은 없습니다.

CC BY 녹음을 사용한 음원을 배포할 때는 출처를 표기해야 합니다. SynthDive는 렌더할 때마다 표기가 필요한 녹음이 쓰였는지 확인해 `attribution_required` 값으로 알려 주고, 필요한 경우 표기 문구를 담은 `.credits.txt` 파일을 WAV 옆에 만듭니다. 음원이 여러 개라면 `synthdive credits` 명령으로 표기 문구를 하나로 합칠 수 있습니다. 내장 음원의 전체 출처는 [CREDITS.txt](synthdive/banks/CREDITS.txt)에 정리되어 있습니다.

## 문서

더 자세한 내용은 아래 문서에서 확인할 수 있습니다.

| 문서 | 내용 |
| --- | --- |
| [레퍼런스](docs/reference.md) | 모든 음색과 주법, 프리셋, 샘플러, 악보 규칙을 설명합니다 |
| [작곡 가이드](docs/composition/README.md) | 에이전트가 곡을 의뢰받았을 때 따르는 작업 순서를 설명합니다 |
| [AGENTS.md](AGENTS.md) | 에이전트가 이 저장소에서 지켜야 할 규칙을 담고 있습니다 |

테스트는 다음 명령으로 실행합니다.

```sh
python3 -m unittest discover -s tests
```
