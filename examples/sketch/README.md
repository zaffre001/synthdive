[English](README.en.md) · **한국어**

# 같은 피아노로 다른 루프 쓰기

저장소 루트에서 `python3 -m examples.sketch.render`를 실행하면 이 폴더의 `output/`에 악보와 WAV가 생긴다. 저장소에는 없는 파일이라 아래에는 링크 대신 경로를 적었다. 네 파일은 각각 96 BPM, 4/4박자, 8마디로 한 바퀴가 20초다. 이 예제에서만 통합 음량을 약 −16.2 LUFS로 맞췄다.

먼저 A(`output/A.wav`) · B(`output/B.wav`) · C(`output/C.wav`)를 같은 음량으로 듣는다. 한 바퀴가 끝나고 첫 마디로 넘어갈 때 방금 들은 구절 중 어떤 리듬을 떠올릴 수 있는가? 그다음 D(`output/D.wav`)에서 같은 구절이 어느 부분까지 들리는지 확인한다.

| 악보 | 출발점 | 다시 들어 볼 곳 |
| --- | --- | --- |
| A<br>`output/A.json` | 기존 피아노곡 `nocturne`의 템포를 맞췄다. | 매 마디의 낮은 음과 그 위를 오르내리는 왼손을 따라간다. |
| B<br>`output/B.json` | `sketch` 시드 7 | 1–2마디에 베이스는 도를 유지한 채 위의 화음만 바뀐다. 5마디에 첫 구절이 돌아온다. 끝의 레♭가 다음 바퀴의 도로 내려간다. |
| C<br>`output/C.json` | `sketch` 시드 22 | 첫 마디에서 반주가 먼저 시작한다. 4마디 후반에는 시♭ 장화음의 레가 레♭로 내려간다. 마지막 두 마디는 화음이 3박, 3박, 2박씩 간다. |
| D<br>`output/D.json` | B를 바탕으로 [직접 고친 편곡](render.py) | 첫 두 마디 선율을 보존했다. 5마디에서 같은 리듬 아래 저음이 미♭에서 레로 내려간다. 6마디에 주선율이 비운 자리에서 베이스가 대답한다. |

A는 비교용 기존 곡이다. 사용자가 이전에 들은 버전은 확인되지 않았다. B와 C에서는 선율과 반주를 함께 바꿨으므로 어느 한 요소가 선호를 결정했다고 해석하지 않는다. [버전과 청취 기록](context.json)에서 이어 작업한다.

## 동기 하나를 고친 뒤 다시 듣기

`sketch`는 짧은 리듬과 음정 윤곽을 따로 골라 첫 구절을 만든다. 네 가지 화성 설계에서 구절별 진행을 조합하고, 앞뒤 음정과 화음에 맞춰 선율을 조정한다. 짧은 비화성음은 한두 반음씩 움직여 화음 안의 음으로 이어진다. 마지막 음을 고를 때는 첫 음으로 돌아올 거리도 고려한다. 같은 시드와 길이로 다시 만들면 같은 악보가 나온다.

이 예제는 B의 5마디 첫 박을 비운다. 저음과 화음을 그대로 두고 같은 위치에서 멜로디가 늦게 들어왔을 때의 차이를 듣는다.

```sh
python3 - <<'PY'
import json
from pathlib import Path
from synthdive import preset, render

score = preset("sketch", seed=7, bars=8)
melody = [e for e in score["events"] if e["part"] == "melody"]
render(dict(score, events=melody), "output/solo.wav")
score["events"] = [e for e in score["events"]
                   if e["part"] != "melody" or not 16 <= e["at"] < 17]
render(score, "output/space.wav")
Path("output/space.json").write_text(json.dumps(score, indent=2)+"\n", encoding="utf8")
PY
```

`melody`, `chords`, `bass`는 독립 파트다. 다른 악기에 맡길 때는 해당 파트의 `layers`와 음역을 확인한다. 독주 WAV는 전체 믹스와 별도로 정규화되므로 다시 합칠 때는 원래 악보를 쓴다. 기존 진행에서 벗어나려면 [선율과 진행 비교](../../docs/composition/README.md#melody)에 따라 베이스와 안쪽 성부를 직접 다시 쓴다.
