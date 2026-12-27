# 전곡에서 첫 주제가 돌아오는 순간 듣기

[비교판 열기](output/index.html) · [시안과 편곡 기록](context.json) · [작곡 가이드](../../docs/composition/README.md#form) · [록 기타 조정과 음색 비교 재현](../../docs/composition/rock-guitar.md)

저장소 루트에서 다음 명령을 실행하면 `output/`에 WAV 116개와 각 JSON 악보, 필요한 크레딧, 비교판이 생긴다. 이전 녹음을 따로 보관했다면 `output/r7/`부터 `output/r10/`까지 각 폴더에 `tracks.json`과 해당 WAV가 있을 때만 비교판에 그 회차의 버튼이 나타난다. 옮길 때는 이 폴더 전체를 함께 복사한다.

```sh
python3 -m examples.song_form.render
```

첫 바퀴는 처음부터 듣고, 두 번째에는 비교판의 구간 이름을 눌러 첫 주제와 돌아온 주제를 비교한다. 기존 29종에는 **8마디 듣기** 버튼도 있다. **전체 반복**은 현재 선택한 WAV 전체를 반복한다. 파형은 곡별로 1박을 8등분한 구간의 RMS를 최댓값에 맞춰 그린다. 재생 음량은 가장 작은 파일의 전체 RMS에 맞춰 낮추므로 체감 음량은 다를 수 있다. 내려받는 WAV에는 이 보정을 적용하지 않았다.

<a id="band"></a>
## 팝·록 네 곡

[비교판](output/index.html)에서 **첫 후렴 한 마디 전**과 **마지막 후렴 한 마디 전**을 번갈아 누른다. 같은 곡에서 후렴 첫 네 마디를 기억해 두면, 마지막에 그 선율을 누가 다시 불러오는지와 뒷부분의 대답이 어떻게 바뀌는지 들린다.

| 전곡과 주선율 | 첫 후렴 | 마지막 후렴 |
| --- | --- | --- |
| [제이팝 · 세탁기 속 영수증](output/jpop.wav) · [피아노](output/jpop-lead.wav) | **32초** · 15마디부터 끌어 온 미를 B7의 레♯으로 풀고, 16분쉼표 뒤에 같은 음을 두 번 짧게 친다. F♯m9–B13–Emaj9–G♯7/C. | **64초** · 브리지 전반에서 드럼을 뺀다. 돌아온 선율은 37마디에서 솔♯까지 올라갔다가 마지막에 미로 내려온다. |
| [브릿팝 · 일요일의 절반](output/britpop.wav) · [기타와 피아노](output/britpop-lead.wav) | **32초** · 피아노가 물러나면 기타가 첫 음 라를 두 박 붙든다. Dadd4–Am7–Cadd9–Em7. | **74.7초** · 28마디를 드럼 혼자 채운 뒤 양쪽 기타와 현악기가 돌아온다. 33마디부터는 선율의 도착점이 레에서 솔로 올라간다. |
| [제이락 · 렌즈에 맺힌 소금](output/jrock.wav) · [리드](output/jrock-lead.wav) | **21.3초** · 1번 줄 2→5프렛 슬라이드와 7프렛 해머온을 한 번에 잇는다. Bm–G–Bm/F♯–A. | **69.3초** · 48초에 두 번째 후렴, 64초에 솔로가 시작된다. 벤딩이 풀린 뒤 68초부터 드럼만 한 마디 연주한다. |
| [브릿락 · 적색편이](output/britrock.wav) · [리드](output/britrock-lead.wav) | **22.5초** · 리프를 나눠 치던 기타와 베이스가 같은 리듬으로 모인다. A–B/D♯–F♯m–C♯7/G♯. | **52.5초** · 스네어가 셋잇단음으로 몰아친 뒤 마지막 한 박을 비운다. 34마디에서 줄을 온음 밀어 올렸다가 미로 돌아온다. |

### 예전 기타 솔로와 번갈아 듣기

제이락이나 브릿락에서 **리드 기타만**을 누르고 **긴 고음 듣기**를 선택한다. 이전 녹음이 있다면 **음색 수정 전**과 **새 기타 음색**을 오가면 같은 연주와 앰프에서 고음의 질감만 비교할 수 있다. **기준 톤으로 듣기**는 새 음색에 예전 앰프와 페달을 적용한다. **초기 연주**는 앰프를 바꾸기 전의 녹음이다.

이전 녹음이 없어도 [기타 음색 비교 예제](../../docs/composition/rock-guitar.md#같은-연주로-다시-비교하기)로 같은 연주에서 음색만 바꿔 들을 수 있다. 피크가 닿은 뒤에도 줄의 결이 남는지 들어 본다.

제이락은 19.5초와 78.7초, 브릿락은 22.5초와 52.5초가 비교하기 좋다. SG 녹음의 음높이를 따라가도록 Shinyguitar의 배음을 섞고, 피크가 스치는 소리와 뮤트한 옆줄의 접촉음을 더했다. `pickup_texture`는 제이락에서 긴 고음 0.97, 연결음 0.59를 썼다. 브릿락에서는 긴 음에서 마찰음이 튀어 각각 0.86과 0.52로 낮췄다.

### 벤딩과 비브라토 비교

**긴 음 수정 전**과 **음색 수정 전** 사이에서는 벤딩과 비브라토의 변화를 들을 수 있다. 아래 측정값은 이 두 녹음에서 구했다.

- **제이락 78.7초**에 도를 레까지 밀어 올리고, 약 0.59초 뒤부터 줄을 풀어 도로 돌아온다. 리드에서 음을 친 뒤 100~200 ms 구간과 마지막 100 ms 구간을 비교하면 평균 음량(RMS)이 수정 전에는 0.3 dB, 수정 후에는 8.4 dB 줄어든다.
- **브릿락 22.5초**에는 1번 줄 9프렛에서 12프렛으로 미끄러져 올라간 뒤 소리를 줄이며 9프렛으로 내려온다. **52.5초**에는 같은 미를 9프렛에서 반음 세 개만큼 밀어 올려 낸 뒤 줄을 풀어 도♯으로 돌아온다.

비교판에서 다른 벤딩을 들으려면 **벤딩 전부터**를 누른다.

- **제이락 64초**에 솔로가 시작된다. 51마디에서 온음으로 밀어 올린 시안은 풀 때 파까지 내려가 다음 파♯을 다시 짚어야 했다. 반음으로 바꿔 파♯에서 솔로 올라갔다가 다음 음인 파♯으로 돌아온다. 줄을 민 뒤 239 ms부터 짧게 흔들고, 이어지는 미는 풀링오프로 받는다.
- **브릿락 60초**부터 두 마디를 듣는다. 34마디의 미를 파♯까지 밀어 올리고 297 ms 뒤부터 제이락보다 느리고 넓게 흔든다. 원음으로 돌아올 때는 피크를 다시 대지 않는다. 도입에서는 짧은 기타 응답에 팜뮤트와 고스트 노트를 섞었다.

비교에 쓴 [첫 솔로](../guitar/first.json)와 [레가토 솔로](../../synthdive/pick_band.py)는 `python3 -m examples.guitar.render --take all`로 다시 들을 수 있다. 첫 솔로에서처럼 긴 음은 SG 녹음 위에 피크의 접촉음과 손을 떼는 소리를 섞었다. 짧은 응답까지 같은 방식으로 처리하니 피킹이 묻혀 짧은 단음에는 밝은 피킹 녹음을 그대로 남겼다. 리드의 오버드라이브를 뺀 뒤에는 짧은 음과 긴 음의 세기 차이가 더 잘 들렸다.

### 같은 연주에서 비교한 기타 톤

**기준 톤**과 **새 기타 톤**은 같은 악보에서 일렉기타의 효과 체인만 다르다. 기타만 떼어 듣고 같은 버튼을 한 번 더 눌러 합주로 돌아와도 재생 위치가 유지된다. 파트만 들을 때는 파트 자체의 잔향을 남기고 공통 룸을 끈다. 아래는 이번 합주를 들어 보고 정한 설정이다.

| 기타와 기준 합주 | 바꾼 이유와 설정 |
| --- | --- |
| [제이팝 클린 기타](output/jpop-rhythm.wav) · [기준 합주](output/jpop-studio.wav) | 피아노가 들어오는 순간 기타가 앞에 들렸다. 앰프 게인을 초안의 3.1에서 2.1로 낮추고 짧은 룸을 썼다. 도입 두 번째 마디에 기타가 먼저 멈춘다. 피아노만 들으면 두 버전이 같다. |
| [브릿팝 리듬 기타](output/britpop-rhythm.wav) · [기준 합주](output/britpop-studio.wav) | 어쿠스틱 스트로크를 왼쪽에 남기고 오른쪽 일렉기타에 느린 코러스를 걸었다. 낮은 파워 코드의 세기를 줄여 위쪽 화음이 길게 남도록 했다. |
| [제이락 리듬 기타](output/jrock-rhythm.wav) · [기준 합주](output/jrock-studio.wav) | 밀폐형 4×12 리듬 게인을 34에서 19로 낮춰 다운스트로크 사이가 들리게 했다. 리드는 첫 솔로의 스튜디오 앰프에 게인 24를 쓰고, 22 ms의 짧은 반사음과 점8분음표 딜레이를 섞었다. |
| [브릿락 리듬 기타](output/britrock-rhythm.wav) · [기준 합주](output/britrock-studio.wav) | 2×12 리듬 게인을 22에서 15로 내렸다. 리드는 스튜디오 앰프 게인 23으로 바꾸고 코러스를 빼서 비브라토가 시작되기 전의 음이 흔들리지 않도록 했다. |

### 악보와 이전 청취 기록

[팝 악보](../../synthdive/pop_forms.py)와 [록 악보](../../synthdive/rock_forms.py)는 한 행이 한 마디다. 길이는 16분음표 단위다. [검사 코드](../../tests/test_forms.py)는 시작점을 한 마디씩 옮기며 네 마디의 코드 근음과 주선율 음정을 따로 비교한다. 조옮김과 코드의 전위, 리듬 차이를 무시해도 네 곡 사이에서 같은 네 마디가 나오지 않는다. 같은 곡의 후렴은 의도적으로 반복했다.

제이락은 직전 곡에서 리드 기타가 64마디 모두 새 음을 시작했다. 이번 곡은 13마디에서 리드가 새 음을 치지 않는다. 세 후렴 직전의 마지막 드럼 타격과 후렴 첫 박의 간격은 순서대로 1박 반, 16분음표 하나, 1박이다. 이 차이가 들리도록 세 번의 필인을 각각 따로 썼다.

<a id="브릿락과-제이락-리드-기타"></a>
**직전 곡**은 r7 녹음이 있는 경우에만 표시한다. **이전 곡**에는 더 이른 시안이 남아 있다. [브릿락](output/britrock-v1.wav)은 **이전 곡**, [제이락](output/jrock-v1.wav)은 **첫 시안**을 열면 **앰프 · 기존 연주**와 **앰프 · 새 연주**로 주법만 비교할 수 있다. 다른 곡으로 바꾸면 재생 위치는 처음으로 돌아간다.

배포할 때는 WAV 옆의 [제이팝](output/jpop.credits.txt) · [브릿팝](output/britpop.credits.txt) · [제이락](output/jrock.credits.txt) · [브릿락](output/britrock.credits.txt) 크레딧을 확인한다.

## 일렉기타 음색 비교

일렉기타 앰프를 기본으로 쓰는 프리셋은 13종이다. 위 네 곡 외의 기타 프리셋은 **이전 톤**과 **앰프 기본음**을 눌러 비교한다. 이전 톤은 각 음에 걸었던 드라이브와 기존 파트 설정을 따른다. 기존에 저장한 악보는 설정이 그대로 남는다.

- [Pick Solo](output/pick_solo.wav)와 [이전 톤](output/pick_solo-before.wav)에서 첫 슬라이드와 5마디의 높은 벤딩을 비교한다. [Pick Band](output/pick_band.wav)로 바꾸면 리듬 기타와 베이스, 드럼을 따로 확인할 수 있다.
- [Electric](output/electric.wav)과 [이전 톤](output/electric-before.wav)에서 프렛을 옮길 때 소리가 얼마나 이어지는지 듣는다. 23마디의 D가 A7 위에서 C♯으로 내려간다.
- [블루스](output/blues.wav)는 짧은 딜레이, [Afterglow](output/afterglow.wav)는 낮은 게인과 코러스, [Pocket](output/pocket.wav)은 짧은 룸을 사용한다. [톤별 설정](../../docs/reference.md#일렉기타-페달과-레가토)은 악보에서 파트마다 교체할 수 있다.

## 구간 비교

| 들을 곡 | 첫 주제와 달라진 지점 |
| --- | --- |
| [EDM](output/edm.wav) · [악보](output/edm.json) | 30초에 나온 드롭이 45초부터 사라진다. 60초부터 두 박마다 세 번 나오는 보컬이 67.5초에 킥과 함께 다시 후렴으로 들어간다. |
| [Future Bass](output/future_bass.wav) · [악보](output/future_bass.json) | 19.2초에 첫 드롭, 32초에 잘라 남긴 보컬, 38.4초에 긴 선율이 이어진다. 57.6초에 돌아온 드롭은 D7에서 Gm으로 맺는다. |
| [Bastion](output/bastion.wav) · [현악](output/chamber.wav) · [관악](output/windswept.wav) · [시계탑](output/clocktower.wav) | 1~4마디의 동기를 기억해 둔다. 17마디부터 반주가 쉬고 25마디에 처음 선율이 돌아온다. Bastion은 33.1초부터 오보에, 49.7초부터 금관과 현악이 이끈다. |
| [재즈](output/jazz.wav) | Dm9–G13–Cmaj9에서 피아노 안쪽 두 음이 F·C → F·B → E·B로 이어진다. 브리지에서는 Gm7–C7–Fmaj7으로 도착점을 바꾼다. [버클리의 가이드 톤과 컴핑 수업](https://online.berklee.edu/courses/berklee-keyboard-method)을 참고했다. |
| [블루스](output/blues.wav) | 12마디 안에서 첫 네 마디의 질문을 IV 위에서 바꾸고 마지막 네 마디로 대답한다. 30초부터 피아노 솔로 첫 네 마디에서 반주가 첫 박만 짚고, 60초에 기타가 돌아온다. [Open Music Theory의 블루스 작곡 연습](https://viva.pressbooks.pub/app/uploads/sites/12/2025/02/COMP-blues-audio-option.pdf)을 참고했다. |
| [Drift](output/drift.wav) · [Waterlily](output/waterlily.wav) · [Afterglow](output/afterglow.wav) | 5마디와 21마디에서 같은 구절을 찾는다. 마지막 네 마디는 다음 도입부로 넘어갈 때의 긴장을 남긴다. |
| [Nocturne](output/nocturne.wav) · [Grove](output/grove.wav) · [Piano Study](output/piano_study.wav) | 9마디부터 피아노 왼손과 하프의 셋잇단음, 페달 피아노의 엇박을 비교한다. |
| [Legato](output/legato.wav) · [Electric](output/electric.wav) · [Trail](output/trail.wav) | 기타 두 곡에서는 한 번 튕긴 줄로 이웃 음을 잇는다. Trail은 17마디에 드럼을 쉬고 피치카토를 남긴다. |
| [Raindrops](output/raindrops.wav) · [Boardwalk](output/boardwalk.wav) · [Plaza](output/plaza.wav) · [Lanterns](output/lanterns.wav) | 13~16마디의 3대4 리듬, 손 타악기 문답, 두 마디에 걸친 3–2 클라베를 비교한다. |
| [Pocket](output/pocket.wav) · [Backbeat](output/backbeat.wav) | 같은 슬랩 베이스와 기타에 드럼만 바꾼다. 기타가 쉬는 브레이크에서 고스트 노트를 듣는다. |
| [Pursuit](output/pursuit.wav) · [FM Drive](output/fm_drive.wav) · [Overdrive](output/overdrive.wav) | 후렴 뒤 네 마디를 비우고 21마디부터 빌드한다. 25마디의 강박으로 돌아오기 직전에 당김음을 쓴다. |
| [Pick Riff](output/pick_riff.wav) · [Pick Band](output/pick_band.wav) · [Pick Solo](output/pick_solo.wav) | 같은 리프에 더블 트래킹, 베이스와 드럼, 독립 리드를 차례로 더한다. 마지막 네 마디는 C–Am–B7–Em으로 바꾼다. |
| [Nightbus](output/nightbus.wav) · [Blue Hour](output/blue_hour.wav) | 9마디 솔로에서 색소폰과 FM 건반을 대조한다. 17마디부터 편성을 줄였다가 25마디에 첫 주제로 돌아온다. |

현악과 관악은 WAV 옆의 [현악 크레딧](output/chamber.credits.txt)과 [관악 크레딧](output/windswept.credits.txt)을 확인한다. 한 곡만 다시 만들 때는 다음과 같이 별도 경로에 쓴다.

```sh
python3 -m synthdive bgm jrock -o output/jrock.wav --score-out output/jrock.json
python3 -m synthdive bgm edm --bars 8 -o output/edm-clip.wav
```
