[English](README.en.md) · **한국어**

# 한 동작, 세 가지 소리

- 비교판 열기: `output/SynthDive-SFX.html`
- 전체 15.9초 듣기: `output/compare.wav`
- [시안과 피드백 기록](context.json)

`output/`의 파일은 렌더할 때 생기며 저장소에 없습니다. 그래서 링크 대신 이 폴더 기준의 경로를 적었습니다. [다시 만들기](#다시-만들기)의 마지막 명령으로 만들 수 있습니다. 15.9초 전체는 [SynthDive 사이트](https://zaffre001.github.io/synthdive/ko/#listen)에서도 들을 수 있습니다.

비교판에서 **행 이름**을 누르면 한 동작을 카툰풍 → 실사풍 → SF풍 순으로 들을 수 있습니다. **열 이름**은 한 게임에서 이어질 여섯 동작을 재생합니다. 파형을 누르면 그 소리만 듣고 WAV로 저장할 수 있습니다. 브라우저에서 오프라인으로 작동합니다.

| 동작 | 카툰풍<br>`output/cartoon/preview.wav` | 실사풍<br>`output/realistic/preview.wav` | SF풍<br>`output/sci-fi/preview.wav` |
| --- | --- | --- | --- |
| 메뉴 이동 `move` | 작게 튀는 방울 | 버튼의 얕은 접촉 | 짧은 센서 신호 |
| 선택 `confirm` | 두 번 높이 뛰기 | 누른 뒤 걸쇠가 물림 | 신호가 겹치며 인증 |
| 취소 `cancel` | 아래로 미끄러져 툭 | 밀어 닫고 멎음 | 두 번 끊기며 하강 |
| 아이템 획득 `pickup` | 마림바가 오르고 종이 남음 | 주머니 속 금속이 흔들림 | 스캔 뒤 수신 완료 |
| 공격 `attack` | 몸을 뒤로 당겼다 휘두름 | 칼이 공기를 가르며 스침 | 코일 충전 후 방전 |
| 피격 `hurt` | 철썩 맞고 용수철처럼 흔들림 | 둔탁한 충격 뒤 장비가 떨림 | 보호막이 깨지고 신호가 사라짐 |

이 비교에서는 세 가지 가상 게임을 가정했습니다. 공격은 무기를 쓰는 동작, 피격은 플레이어가 피해를 입는 순간입니다. 실사풍은 생활 녹음과 가공한 노이즈로 상황을 재구성했습니다. 특정 게임의 BGM은 섞지 않았습니다.

## 다시 만들기

SynthDive 저장소 루트에서 실행합니다. 마지막 명령이 이 폴더의 `output/`에 18개 WAV와 개별 악보 JSON, 스타일별 모음, 비교판과 ZIP을 만듭니다. 따로 편집할 악보는 먼저 복사해 두세요.

```sh
python3 -m synthdive sfx attack --style cartoon --seed 7 -o output/swish.wav --score-out output/swish.json
python3 -m synthdive render output/swish.json -o output/replay.wav
python3 -m examples.sfx_styles.render
```

```python
from synthdive import preset, render

score = preset("attack", seed=7, style="sci-fi")
render(score, "output/blast.wav")
```

각 파일은 48 kHz, 16비트 스테레오입니다. 녹음 출처(`output/credits.txt`)와 개별 악보의 `peak_db` 값을 함께 제공합니다. 실제 프로젝트에 적용할 때는 해당 BGM, 반복 입력, 캐릭터 동작 시점과 함께 확인하세요.
