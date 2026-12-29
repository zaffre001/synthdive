[English](README.en.md) · **한국어**

# 검은 성문 · 네 성부로 듣는 와, 오, 아, 우

- [V4 음색 비교와 연주 방법](TONES.md): 같은 구절 네 번 듣기 `output/v4/voices.wav`, 새 음색을 적용한 관현악판 `output/v4/black-gate-boss.wav`
- [V3 보스전 관현악판과 반복 재생 안내](BATTLE.md): 감상용 완주판 `output/v3/black-gate-boss.wav`, 게임용 루프 `output/v3/black-gate-loop.wav`

`output/`의 파일은 렌더할 때 생기며 저장소에 없습니다. 그래서 링크 대신 이 폴더 기준의 경로를 적었습니다. 저장소 루트에서 `python3 -m examples.choir.render`가 `v2`를, `python3 -m examples.choir.render_battle`이 `v3`을, `python3 -m examples.choir.tones`가 `v4`를 만듭니다. V3 완주판의 앞 45초는 [SynthDive 사이트](https://zaffre001.github.io/synthdive/ko/#listen)에서 들을 수 있습니다.

## 무반주 합창

- 23초 전투 예시: `output/v2/black-gate.wav`
- 20초 발음 비교: `output/v2/sections.wav`
- 오프라인 연주판: `output/v2/SynthDive-Choir.html`
- WAV와 악보 묶음: `output/v2/SynthDive-Choir.zip`

전투 예시는 136 BPM의 무반주 합창입니다. 처음에는 짧게 끊는 저음과 높은 응답이 맞물립니다. 약 7.5초에 ‘우’로 소리가 작아지고, 11초부터 음역이 벌어집니다. 마지막 화음의 잔향까지 한 번 재생합니다.

수정판은 성부마다 여섯 명의 목소리를 겹쳤습니다. 음마다 재생 속도와 음량을 한 번만 정해 가수의 강약과 비브라토를 살렸습니다. 전투 예시에서는 소프트 클리핑을 끄고, 베이스의 중심음을 D3로 올렸습니다. D2는 네 곳에서 작게 덧댔습니다. 들숨은 구절 사이에만 따로 넣었습니다. 악보에 직접 넣을 때는 `{"voice": "choir_breath", "at": 0, "gain": 0.11}`처럼 음높이를 생략하세요.

발음 비교에서는 성부마다 **와 → 오 → 아 → 우**를 같은 음으로 냅니다.

| 비교 시작 | 성부 | 악보의 `voice` | 연주 음역 | 샘플 음 | 연주판 단축키 |
| --- | --- | --- | --- | --- | --- |
| 0초 | 베이스 | `choir_bass` | D2–A3 | D3 | Z X C V |
| 5초 | 테너 | `choir_tenor` | C3–A4 | A3 | A S D F |
| 10초 | 알토 | `choir_alto` | F3–D5 | F4 | Q W E R |
| 15초 | 소프라노 | `choir_soprano` | C4–A5 | A4 | 1 2 3 4 |

## 원하는 소리 고르기

- 별도로 제공한 HTML은 소리를 내장합니다. ZIP의 연주판은 이웃한 WAV를 읽으니 폴더 전체를 풀고 여세요. 짧게 또는 길게를 고르고 발음을 누르면 서로 다른 성부를 겹쳐 들을 수 있습니다. 혼성 합창은 네 음을 D단조 화음으로 함께 냅니다. Esc로 모두 멈추고 마지막으로 고른 WAV를 저장할 수 있습니다.
- ZIP 안의 `output/v2/short`와 `output/v2/long`에는 각 20개씩 WAV와 같은 이름의 JSON 악보가 있습니다. 예를 들어 `long/bass-wa.wav`는 저음 ‘와’, `short/choir-o.wav`는 혼성 합창 ‘오’입니다. 각 성부 파일은 잔향을 빼고 혼성 파일에는 잔향을 넣었습니다. 개별 WAV는 각각 피크를 맞췄으므로 합창 밸런스는 혼성 악보를 참고하세요.
- 짧은 발성은 0.32초, 긴 발성은 3초입니다. 감쇠와 잔향을 포함한 WAV 길이는 성부별 0.58초와 3.6초, 혼성 2.45초와 5.2초입니다. 모든 WAV는 48 kHz, 16비트 스테레오입니다.
- `articulation`은 `wa`(와), `o`(오), `a`(아, 기본값), `u`(우)입니다. 같은 성부와 모음의 같은 기준음에 해당하는 음표는 두 테이크가 번갈아 납니다. `duration`을 길게 쓰면 첫 발음은 한 번만 나고 뒤의 모음이 이어집니다. 한 음을 여러 옥타브로 겹치려면 `voice` 대신 `"part": "choir_octaves"`를 쓰고 가장 높은 음을 F4–A5에서 고르세요.

## 다시 만들기

SynthDive 저장소 루트에서 실행합니다. 악보를 고칠 때는 생성 파일을 복사해 두세요. 전체 렌더 명령은 출력 폴더의 같은 이름 파일을 갱신합니다.

```sh
python3 -m examples.choir.render
python3 -m synthdive render examples/choir/output/v2/black-gate.json -o output/black-gate.wav
python3 -m synthdive sfx choir_vowels -o output/sections.wav --seed 7
python3 -m synthdive sfx choir_satb -o output/mixed.wav
```

[작업 기록](context.json) · [전투 예시 악보 생성 코드](score.py)

## 크레딧

배포할 때 `output/v2/CREDITS.txt`의 제작자, 출처, 라이선스와 변경 내역을 포함하세요. Julia Wilkins, Prem Seetharaman, Alison Wahl, Bryan Pardo의 [VocalSet v1.2](https://zenodo.org/records/1442513) 녹음 93개에서 모음과 들숨을 골랐습니다. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)입니다. 성악가 20명의 모음을 음정과 길이에 맞춰 가공하고 겹쳤습니다. 알토는 메조소프라노·카운터테너·소프라노 녹음을 함께 쓰며, 일부 가수는 두 성부에 참여합니다. ‘와’는 ‘우’에서 짧게 ‘오’를 거쳐 ‘아’로 이어지도록 편집했습니다.
