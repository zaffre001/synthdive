[English](TONES.en.md) · **한국어**

# 검은 성문 V4 · 네 가지 합창 음색

기존 합창을 그대로 두고 아주 여린 발성, 한 음 안에서 소리를 키웠다 줄이는 발성, 강한 발성을 별도로 녹음한 자료를 더했습니다. V3와 비교할 때 곡의 음정, 리듬, 악기 배치와 공간감은 같습니다. 가수 조합과 발성, 성부별 음량만 바뀝니다.

`output/v4/`의 파일과 아래의 `Choir-Tones.zip`, `Black-Gate-V4.zip`은 렌더할 때 생기며 저장소에 없습니다. 저장소 루트에서 `python3 -m examples.choir.tones`로 만들 수 있습니다.

## 합창 음색을 골라 듣기

`Choir-Tones.zip`을 전부 풀고 `output/v4/Choir.html`을 여세요. 짧게 또는 길게를 고른 다음 한 성부의 모음을 누르세요. 상단의 음색을 바꾸면 마지막으로 고른 발음을 새 음색으로 다시 듣습니다. 혼성 합창을 누르면 네 성부가 D단조 화음을 냅니다. 아래쪽의 저장 버튼으로 지금 들은 WAV를 저장할 수 있습니다.

`voices.wav`에서는 네 조합이 같은 구절을 부릅니다. ‘와 → 오 → 아 → 우’의 전체 구절마다 청감 음량을 −15.3 LUFS로 맞췄습니다. 모음 안의 강약은 유지했습니다.

| 시작 | 음색 | 성부당 가수 | 특징 |
| --- | --- | --- | --- |
| 0초 | 기존 혼성 | 6명 | 기존 검은 성문의 발음과 두께 |
| 8초 | 피아니시모 · pp | 3명 | 부드러운 모음과 여린 첫소리 |
| 16초 | 메사 디 보체 · messa di voce | 2명 | 한 음을 유지하며 커졌다 작아지는 두 목소리 |
| 24초 | 포르테 · forte | 5–6명 | 힘 있는 첫소리와 선명한 고음 |

`output/v4/vowels/` 아래에 기존 음색 40개와 새 음색 120개가 있습니다. 음색별로 짧은 발성과 긴 발성, 베이스·테너·알토·소프라노·혼성 합창, 네 모음을 조합했습니다. 개별 WAV의 피크는 −3 dBFS이며 잔향은 혼성 WAV에만 넣었습니다. 각 파일과 이름이 같은 JSON은 편집할 수 있는 악보입니다.

## 연주에 쓰기

`Black-Gate-V4.zip`에서 `black-gate-boss.wav`는 106.5초 감상용입니다. 약 51초에 독주 바이올린 아래로 여린 고음 합창이 들어옵니다. 약 59초부터 높은 성부가 소리를 키웠다 줄입니다. 약 79초에 포르테가 도입의 문답을 다시 부릅니다.

`black-gate-loop.wav`는 136 BPM, 4/4박자 56마디의 게임용입니다. 48 kHz에서 4,743,529프레임 전체를 반복하세요. `stems`의 합창·현악·금관·팀파니·보조 타악기 WAV 다섯 개는 같은 시점에 각각 0 dB로 시작하면 원래 음량 비율로 합쳐집니다. 전체 믹스와 동시에 재생하면 음량이 커집니다.

SynthDive에서 네 성부의 `voice` 뒤에 `_pp`, `_messa`, `_forte`를 붙이면 됩니다. 기존 악보의 음색은 변하지 않습니다. 같은 성부와 음색, 기준음, 발음에는 두 가지 연주가 번갈아 나옵니다. 발성에 따른 음색의 차이와 별도로 `velocity`와 `gain`으로 음량을 조절하세요.

```json
{
  "kind": "sfx", "length": 4, "room": 0.17,
  "events": [
    {"voice": "choir_alto_pp", "pitch": "F4", "articulation": "u", "duration": 2.6, "velocity": 77},
    {"voice": "choir_soprano_messa", "pitch": "A4", "articulation": "a", "duration": 2.6, "velocity": 96}
  ]
}
```

저장소 루트에서 다음 명령으로 합창을 들어 보거나 두 음원 묶음을 다시 만듭니다. 마지막 명령은 V4에만 WAV, JSON, 연주판과 압축본을 씁니다.

```sh
python3 -m synthdive sfx choir_pp -o output/soft.wav
python3 -m synthdive sfx choir_soprano_messa -o output/swell.wav
python3 -m synthdive sfx choir_forte -o output/strong.wav
python3 -m examples.choir.tones
```

## 원본과 출처

[Julia Wilkins, Prem Seetharaman, Alison Wahl, Bryan Pardo의 VocalSet](https://doi.org/10.5281/zenodo.1442513) 자료 중 기존 성악가 20명의 다른 발성을 이용했습니다. 새로 받은 132개 중 123개와 이전부터 있던 48개가 세 음색에 들어갑니다. 성부와 음역별로 세 모음의 음이 안정적인 구간을 골라 가수마다 고정된 재생 속도와 게인으로 배치했습니다. ‘와’는 같은 가수들의 우·오·아를 연결했습니다.

별도 `VocalSet-132.zip`은 새로 받은 파일을 가공 없이 모은 원본 자료입니다. `index.csv`에서 파일마다 실제 사용 여부, 녹음 길이, 원본 링크와 SHA-256을 확인할 수 있습니다. 각 원본은 한 명이 여러 음역에서 같은 모음을 부른 44.1 kHz 모노 WAV입니다. 발음별 연주에 바로 쓸 때는 `Choir-Tones.zip`의 48 kHz 스테레오 파일을 권합니다.

[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)입니다. 게임 등으로 배포할 때는 출처·라이선스·편집 내역(`output/v4/CREDITS.txt`)을 포함하세요. 관현악판의 금관 연결음 등에는 별도의 출처와 라이선스가 기재돼 있습니다.
