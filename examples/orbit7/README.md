[English](README.en.md) · **한국어**

# 궤도 7호 · 헬멧 안에서 듣는 실사풍 수정판

[새 비교판](output/Orbit7-Helmet.html) · [실사풍 수정판](output/helmet/scene.wav) · [실사 초판 → 수정판](output/helmet/before-after.wav) · [카툰풍 → 실사 수정판](output/helmet/scenes.wav)

정거장 회수 대원이 손목 단말기를 조작해 배터리를 장착한다. 경비 드론이 나타나자 코일건을 두 번 쏜다. 보호막에 한 발을 맞고 반격한다. 각 장면은 6.6초이며 [조작 시점](output/helmet/timeline.json)과 [정거장 환경음](output/cabin.wav)이 같다.

## 들어 볼 차이

초판에서 두 연출에 같은 전자 신호를 썼을 때 차이가 작다는 피드백이 있었다. 실사풍 수정판은 듣는 위치를 헬멧 안으로 정했다. **실사 초판 → 수정판**에서 기계적인 움직임과 공간이 어떻게 변했는지 듣고, **무전 끔 → 켬**에서는 [수신기를 끈 버전](output/helmet/scene-muted.wav)과 비교한다. 이때 기계음의 출력 배율을 유지한다.

| 동작 | [A · 카툰풍](output/cartoon/scene.wav) | [B · 실사 수정판](output/helmet/scene.wav) |
| --- | --- | --- |
| 이동 | [센서 방울](output/cartoon/move.wav) | [왼쪽 손목에서 작게 걸리는 접점](output/helmet/move.wav) |
| 선택 | [두 번 위로 튀는 소리](output/cartoon/confirm.wav) | [스위치가 걸리고 열리는 무전 채널](output/helmet/confirm.wav) |
| 취소 | [아래로 미끄러지는 음](output/cartoon/cancel.wav) | [부품의 마찰과 닫히는 접점](output/helmet/cancel.wav) |
| 배터리 장착 | [자석과 반짝임](output/cartoon/pickup.wav) | [레일 마찰과 잠금쇠 뒤의 짧은 수신음](output/helmet/pickup.wav) |
| 코일건 발사 | [늘어졌다 되튀는 탄](output/cartoon/attack.wav) | [짧은 방전과 벽 반사 뒤의 금속 복귀음](output/helmet/attack.wav) |
| 보호막 피격 | [출렁이는 막](output/cartoon/hurt.wav) | [왼쪽에서 맞은 뒤 헬멧 안으로 들어오는 경보](output/helmet/hurt.wav) |

비교판에서 왼쪽 동작은 한 쌍씩, 파형은 한 번씩, 열 제목은 장면 전체를 재생한다. [동작별 비교 WAV](output/helmet/compare.wav)는 환경음을 뺀 상태에서 2.2초마다 다음 동작으로 넘어간다. 동작별 ☆를 누르면 내 조합을 들을 수 있다. 고르지 않은 동작은 미리 듣기에서만 A로 재생된다. 선택과 메모는 페이지를 닫기 전에 ‘청취 기록 저장’으로 내려받는다. [시안 기록](context.json)에 있는 ID와 연결되며 자동 전송하지 않는다.

## 믹스와 편집

- **body**에는 [생활 녹음과 노이즈](output/credits.txt)로 만든 재질과 충격을 담았다. 손목 버튼은 왼쪽, 총은 오른쪽에 두었다. 코일건은 약 43ms에 방전한다. 38ms 간격의 반사와 공간 잔향을 더했다.
- **radio**에는 접속 잡음과 장비의 짧은 상태 신호를 담았다. 중앙에 배치하고 410 Hz 고역 통과 필터와 3010 Hz 저역 통과 필터를 거친 뒤 가벼운 포화를 걸었다. 이 신호에는 정거장 잔향을 보내지 않는다. 음성 대사와 BGM은 사용하지 않았다.
- 출력은 48 kHz, 16비트 스테레오다. 초판과 수정판의 각 파일 뒤에 무음을 붙여 1.2초로 맞추고 FFmpeg ebur128로 크기를 비교했다. 짧은 효과음의 측정치는 참고용이며 연속 입력도 들어 봤다.

저장소 루트에서 첫 명령을 실행하면 음원과 악보, 비교판, ZIP을 만든다. 원본에 손대지 않으려면 편집할 때 `output/helmet/`을 하위 폴더와 함께 복사한다. 두 번째 명령은 실사풍 발사음을 다시 만든다.

```sh
python3 -m examples.orbit7.render
python3 -m synthdive render examples/orbit7/output/helmet/attack.json -o output/coilgun.wav
```

믹스 악보는 같은 폴더 아래의 `stems/`에 있는 두 WAV를 읽는다. 각 재료의 원본 악보도 그 옆에 있다. 무전만 조절하려면 믹스 악보에서 `parts.radio.effects.chain`의 `level_db`를 조절한다. 최종 피크는 `peak_db`로 정규화되므로 원음 크기를 유지하려면 믹스 전체의 배율도 맞춘다.

[초판 비교판](output/Orbit7.html) · [초판 동작별 비교](output/compare.wav) · [초판 장면 비교](output/scenes.wav)
