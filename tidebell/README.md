[English](README.en.md) · **한국어**

# 썰물의 종 · Tidebell

물이 빠지면 섬과 섬 사이에 돌길이 드러난다. 마을에서는 길이 열릴 때마다 종을 다섯 번 울린다. 오늘은 바다에 가라앉은 종루가 같은 소리로 대답했다.

[작품 전체의 소리와 결정 기록](audio-context.json) · [프로젝트별 오디오 가이드](../docs/composition/project-audio.md)

**음원 위치** — 처음 네 곡을 이은 데모를 [SynthDive 사이트](https://zaffre001.github.io/synthdive/ko/#listen)에서 들을 수 있다. `output/` 아래의 WAV, HTML, JSON은 렌더할 때 생기는 파일이라 저장소에 없다. 그래서 링크 대신 `tidebell/` 기준의 경로를 적었다. [다시 렌더하고 수정하기](#다시-렌더하고-수정하기)의 명령으로 모두 만들 수 있다.

## 게임 효과음 6종

- 직접 연주하기: `sfx/output/Tidebell-SFX.html`
- 효과음 모음 · 9.5초: `sfx/output/01-actions.wav`
- 마을과 일반 전투에 섞어 듣기 · 32초: `sfx/output/02-in-game.wav`
- [게임에서 사용하는 법](sfx/README.md)

메뉴 이동, 선택, 취소는 같은 나무 단추에서 출발한다. 아이템을 얻으면 금속에 이어 마을의 종이 울린다. 공격은 날이 지나가는 소리로, 피격은 닿는 순간의 무게로 구분했다. 이동·공격·피격은 세 가지씩 만들어 총 12개 파일로 제공한다. 아래의 동전 실험은 이 중 아이템 획득을 설계할 때 참고했다.

## 종이 울리면 동전을 얻은 걸까?

- 15초 비교 듣기: `pickup/output/pickup-ab.wav`
- 효과음을 뺀 같은 구간: `pickup/output/music-only.wav`

앞뒤 7.5초에 마을과 일반 전투가 같은 순서로 흐른다. 두 장면에서 각각 언제 동전을 얻은 것처럼 들리는지 비교해 본다. A(`pickup/output/pickup-A.wav`)는 마을 종의 첫 두 음을 짧게 울리고, B(`pickup/output/pickup-B.wav`)는 앞에 동전이 부딪히는 소리를 더한다. 두 시안 모두 실험용이다. 기존 본편과 왕복 전환은 유지했다.

두 초판과 마을 악보가 있으면 `python3 -m tidebell.pickup_study`로 다시 만들 수 있다. [실험 조건과 청취 기록](pickup/context.json) · [제작 코드](pickup_study.py)

## 전투를 마치고 다시 마을로

- 복귀만 듣기 · 17초: `skirmish/output/05-skirmish-to-village.wav`
- 마을 → 전투 → 마을 · 32초: `skirmish/output/05-village-roundtrip-v01.wav`
- 바로 복귀와 비교: `skirmish/output/05-return-ab.wav`
- 직접 전환하기: `skirmish/output/Tidebell-roundtrip.html`

왕복본에서는 마을의 첫 네 마디가 지난 **7.5초**에 전투가 시작된다. **22.5초**에 현악기와 낮은 북이 전투를 맺는다. 기타가 파♯를 짚으면 하프와 플루트가 마을 박자를 되찾는다. **24.375초**부터 마을 5마디의 플루트가 이어받는다. 비교본의 첫 15초는 바로 복귀하고 뒤 16.875초는 같은 두 구간 사이에 이 한 마디를 넣었다.

플레이어에서 **마을 재생 → 전투 진입 → 마을 복귀**를 누르면 원하는 시점에 여러 번 왕복할 수 있다. 전투가 시작될 때 마을곡에서 다음에 올 네 마디 구절을 기억한다. 전투가 오래 이어져도 그 구절로 돌아온다. 첫 마디는 마을곡의 마지막 구절을 지나 한 바퀴 돌 때만 다시 나온다.

### 게임에서 복귀 연결구 재생하기

1. 전투 첫 박과 맞닿는 마을의 위치에서 그 시점 또는 이후 가장 가까운 네 마디 구절의 시작을 고른다. 마을 5·17마디에는 플루트(`skirmish/output/05-return-flute.wav`), 1·9·13·21·25·29마디에는 클라리넷(`skirmish/output/05-return-clarinet.wav`)을 쓴다. 매번 하나만 재생한다.
2. 전투 종료 요청이 오면 0.9375초 간격의 큰 박 중 0.234375초의 준비 시간을 확보할 수 있는 첫 박을 고른다. 그 박보다 0.234375초 먼저 연결구를 한 번 시작한다. 플레이어는 예약에 35ms의 여유를 더 둔다.
3. 48 kHz에서 연결구 시작을 0으로 잡는다. 전투 음량은 4,050~13,050프레임에 코사인 제곱 곡선으로 내린다. 마을은 선택한 구절의 7,200프레임 전부터 재생하고 94,050~102,450프레임에 사인 제곱 곡선으로 올린다. 마을 첫 박은 **101,250프레임(2.109375초)**에 온다. 연결구의 나머지는 잔향이다. 이후에는 마을곡만 반복한다.

기존 두 초판과 진입 연결구가 있으면 `python3 -m tidebell.village_return`으로 복귀 음원과 왕복 플레이어를 다시 만들 수 있다. [제작 코드](village_return.py) · 플루트 악보(`skirmish/output/05-return-flute.json`) · 클라리넷 악보(`skirmish/output/05-return-clarinet.json`) · [청취 기록 r6](skirmish/context.json)

## 마을에서 〈한 발 먼저〉 초판으로

- 새 전환 듣기 · 22.5초: `skirmish/output/05-village-to-skirmish.wav`
- 바로 전환과 비교 · 30초: `skirmish/output/05-village-entry-ab.wav`
- 원하는 순간에 직접 전환하기: `skirmish/output/Tidebell-entry.html`

일반 전투는 〈한 발 먼저〉 초판(`skirmish/output/05-skirmish.wav`)으로 정했다. 마을곡(`village/output/01-village.wav`)이 흐를 때 낮은 현이 먼저 들어오고, 하프와 종이 짧게 울린다. 현악기가 도♯까지 올라가면 전투 첫머리의 레 두 음이 이어받는다. 두 곡의 원본은 그대로다. 보스전(`battle/output/04-battle-v03.wav`)과 보스 진입음(`battle/output/04-entry-v03.wav`)도 유지한다.

비교본의 앞 15초는 바로 전환하고 뒤 15초는 연결구를 쓴다. 전투 시작은 각각 **7.5초, 22.5초**다. 플레이어(`skirmish/output/Tidebell-entry.html`)에서 **마을 재생**을 누르고 원하는 시점에 **전투 진입**을 누르면 마을의 다른 구절에서도 들어볼 수 있다.

### 게임에서 한 번만 재생하는 연결구

1. 마을의 큰 박은 0.9375초 간격이다. 전투 첫 음을 그 경계에 맞춘다. 플레이어는 35ms의 예약 여유와 연결구 길이를 확보할 수 있는 가장 가까운 경계를 고른다.
2. 그 경계 **1.40625초 전**에 연결구 WAV(`skirmish/output/05-village-entry.wav`)를 한 번 재생한다. 재생한 지 0.08875초부터 0.52375초까지 마을 음량을 코사인 제곱 곡선으로 1에서 0까지 낮춘다.
3. 연결구의 67,500번째 프레임 경계에서 48 kHz 전투 초판을 첫 음부터 시작한다. 연결구 파일은 잔향을 포함해 3.5초다. 잔향이 끝날 때까지 기다리지 않는다. 이후에는 전투곡 60초만 반복한다.

두 초판이 있으면 `python3 -m tidebell.village_entry`로 연결구와 청취 자료만 다시 만들 수 있다. 연결구 악보(`skirmish/output/05-village-entry.json`) · [제작 코드](village_entry.py) · 일반전 초판이 담긴 다섯 곡(`output/Tidebell-five.wav`) · 최초 네 곡(`output/Tidebell.wav`)

## 〈한 발 먼저〉 v03 마을 전환 실험

아래 플레이어와 전환 예시, 다섯 장면 감상본은 모두 일반 전투 v03을 쓴 당시 자료다. 〈청동 파수꾼〉 초판은 마을과 마디 길이가 달라 이 플레이어에서 바로 교체할 수 없다.

오프라인 플레이어(`skirmish/output/Tidebell-live-v03.html`)를 브라우저에서 열고 재생 중에 **마을**과 **일반 전투**를 번갈아 누른다. 마을, 전투 반주, 전투 선율 세 파일이 HTML 안에 들어 있다. 7초쯤 전투를 누르고 21초쯤 마을로 돌아오면 왕복 예시(`skirmish/output/05-village-roundtrip-v03.wav`)와 비슷한 흐름을 들을 수 있다.

**일반 전투 〈한 발 먼저〉 v03** — 레를 두 번 치는 첫 구절을 남기고 주선율의 메아리와 뒤에서 따로 움직이던 기타를 덜어냈다. 킥과 베이스가 같은 박에 들어오며 엇박 저음은 선율이 새 음을 시작하는 자리를 비운다. 8·17·28마디에서는 종이 주선율을 이어받는다.

수정 전후 · 30초(`skirmish/output/05-skirmish-compare-v03.wav`)에서 v02와 v03의 첫 15초를 차례로 듣는다. 두 구간 다 −17.2 LUFS다. 선율만(`skirmish/output/05-skirmish-v03-lead.wav`) 또는 반주만(`skirmish/output/05-skirmish-v03-backing.wav`) 따로 들을 수도 있다. 두 파일을 같은 위치에서 원래 음량으로 더하면 전투곡 전체(`skirmish/output/05-skirmish-v03.wav`)와 일치한다.

**보스전 〈청동 파수꾼〉** — 가라앉은 종루에 들어서자 파수꾼이 무거운 팔을 들어 올린다. 시♭–라, 미♭–레로 떨어지는 경고가 들린다. 34초 무렵 파수꾼이 잠시 멈추면 현의 떨림과 종소리가 다음 일격을 예고한다. 사용자가 보스전용으로 선택한 v03과 진입음을 원래 경로에 보존했다.

- 필드 → 일반 전투 → 필드 · 31초(`skirmish/output/05-field-to-skirmish-v03.wav`)에서 8초에 교전이 시작되고 23초에 걷던 길로 돌아간다. 필드곡은 끊긴 마디 다음부터 이어진다.
- 일반 전투 → 보스전 · 24초(`skirmish/output/05-skirmish-and-boss-v03.wav`)에서 두 곡의 첫 12초를 같은 음량으로 비교한다. 보스 진입음은 생략했다.
- 보스 진입음과 본편 · 24.5초(`battle/output/04-field-to-battle-v03.wav`)에서 8초에 진입음, 9.5초에 보스전 본편이 시작된다.

전환본은 음악만 편집했다. 실제 게임의 효과음은 포함하지 않았다.

## 일반 전투 v03 감상본의 순서와 게임 루프

- 다섯 장면 발췌 · 1분 19초: `output/00-tour-five-v03.wav`
- 전체 OST · 5분 13초: `output/Tidebell-five-v03.wav`

| 곡 | 발췌본 | 전곡본 | 루프 | 빠르기 | 측정 음량 |
| --- | --- | --- | --- | --- | ---: |
| 부표를 매는 아침 · 마을<br>`village/output/01-village.wav` | 0:00 | 0:00 | 60초 · 32마디 | 6/8, ♩ = 96 | −17.7 LUFS |
| 바다가 길을 내면 · 필드<br>`field/output/02-field.wav` | 0:15 | 1:00 | 64초 · 32마디 | 4/4, ♩ = 120 | −17.2 LUFS |
| 한 발 먼저 · 일반 전투<br>`skirmish/output/05-skirmish-v03.wav` | 0:31 | 2:04 | 60초 · 32마디 | 4/4, ♩ = 128 | −17.2 LUFS |
| 잠긴 종루 · 던전<br>`dungeon/output/03-dungeon.wav` | 0:46 | 3:04 | 64초 · 16마디 | 5/4, ♩ = 75 | −19.1 LUFS |
| 청동 파수꾼 · 보스전<br>`battle/output/04-battle-v03.wav` | 1:02 | 4:08 | 60초 · 28마디 | 4/4, ♩ = 112 | −16.7 LUFS |

파일명 앞의 번호는 곡이 만들어진 순서다. 감상본에서는 필드와 던전 사이에 일반 전투를 배치하고, 보스전 뒤에 마을의 종이 한 번 더 울리는 3.5초짜리 마무리를 넣었다.

하프가 먼저 튕기고 한 옥타브 아래 마림바가 나무 울림을 더한다. 합성 종이 그 뒤로 길게 남는다. 이 악기 조합을 악보에서 `tidebell`이라는 파트로 묶었다. **라–레–미–도♯–레**가 다섯 장면의 공통 신호다.

- **마을**에서 플루트가 종소리를 한 마디에 담아 인사하면 길 건너 클라리넷이 대답한다. 30초에는 오보에가 잠깐 다른 이야기를 꺼낸다.
- **필드**에서 호른이 두 마디에 걸쳐 신호를 길게 분다. 32초에 낮은 현의 반복이 걷히고 플루트와 하프가 남는다. 48초부터 높은 현으로 신호가 돌아온다.
- **던전**에서 한 박자씩 길어진 울림이 젖은 벽에 부딪힌다. 세 박과 두 박이 엇갈리고, 때로는 신호의 세 번째 음이 반음 내려간다. 48초에는 처음보다 한 옥타브 높은 신호가 울린다.

## 일반 전투 v03의 게임 재생 설정

장면별 WAV는 48 kHz, 16비트 스테레오다. 파일 전체를 반복한다. 60초는 2,880,000프레임, 64초는 3,072,000프레임이다. 별도 루프 표식은 없으며 같은 이름의 JSON이 편집용 악보다.

- 일반 전투만 재생할 때는 `skirmish/output/05-skirmish-v03.wav` 하나를 쓴다.
- 마을 전환에는 `village/output/01-village.wav`와 전투의 `05-skirmish-v03-backing.wav`, `05-skirmish-v03-lead.wav`를 쓴다. 이때 전투곡 전체 파일은 끈다. 세 파일을 같은 프레임에서 동시에 시작하고 음량이 0일 때도 계속 재생한다.
- 마을은 6/8의 4분음표 96 BPM, 전투는 4/4의 128 BPM이다. 한 마디는 둘 다 1.875초(90,000프레임)다. 32마디의 화성 흐름은 같고, 전투 안에서 음이 시작하는 위치는 8분음표 단위에 맞췄다.
- 전투 진입은 1마디다. 먼저 마을곡에서 전투 반주로 넘어가고, 마을곡이 사라진 뒤 전투 선율이 들어온다. 복귀는 2마디 동안 반대 순서로 진행한다. [전환 코드](skirmish_v3.py)의 `levels`와 [플레이어](crossfade.html)의 `volume`이 세 음량을 계산한다.
- 필드에서 전투로 넘어갈 때는 전투곡을 처음부터 독립 재생해도 된다. 필드곡은 64초이므로 위 동기화 방식은 마을에만 적용한다.
- 보스전은 진입음(`battle/output/04-entry-v03.wav`)을 한 번 재생하고 **1.5초 뒤**에 `battle/output/04-battle-v03.wav`를 시작한다. 진입음의 마지막 2초는 잔향이다. 본편만 반복한다. 진입음을 생략하고 본편으로 바로 들어가도 된다.

## 청취와 결정 기록

| 시안 | 사용자가 들은 인상 | 다음 작업 |
| --- | --- | --- |
| 청동 파수꾼 v01 · 160 BPM<br>`battle/output/04-battle.wav` | 웅장한 필드 음악처럼 들렸다. | 긴 선율을 잘게 자르고 현과 킥을 엇박에 겹쳤다. |
| 청동 파수꾼 v02 · 160 BPM<br>`battle/output/04-battle-v02.wav` | 너무 빠르고 기존 선율을 빨리 감은 느낌이 들었다. | 새 주제를 만들고 저음 위에서 화음을 바꿨다. 합주가 멈추는 지점을 정하고 다음 타격을 늦췄다. |
| 청동 파수꾼 v03 · 112 BPM<br>`battle/output/04-battle-v03.wav` | 보스전처럼 들려 보스전용으로 선택했다. | [보스전 기록](battle/context.json)의 r3에서 채택하고 일반전 작업을 분리했다. |
| 한 발 먼저 v01 · 128 BPM<br>`skirmish/output/05-skirmish.wav` | 옛스럽게 들렸고 마을과의 연결이 어색했다. | 마을과 한 마디 길이가 같은 점을 활용해 화성과 음색, 전환 방식을 바꿨다. |
| 한 발 먼저 v02 · 128 BPM<br>`skirmish/output/05-skirmish-v02.wav` | 선율과 리듬이 애매하게 겹쳐 불쾌하게 들렸다. | 선율의 메아리와 마을의 기타 응답을 덜고 저음의 타이밍을 통일했다. |
| 한 발 먼저 v03 · 128 BPM<br>`skirmish/output/05-skirmish-v03.wav` | “쿵짝 노랜데? 제일 처음이 낫다” | 킥과 스네어가 번갈아 들리는 패턴이 두드러졌을 수 있다. 편곡을 멈추고 두 초판을 원음으로 다시 제시했다. |
| 한 발 먼저 초판 재선택<br>`skirmish/output/05-skirmish.wav` | 사용자가 처음 곡은 〈한 발 먼저〉 초판이라고 명시했다. | [일반 전투 기록](skirmish/context.json)의 r4에서 본편을 고정했다. r5는 진입, r6는 복귀 전환의 청취 기록이다. |

〈청동 파수꾼〉 v01과 v02의 BPM은 같았다. v02에서는 현과 드럼이 박 사이를 촘촘하게 채웠고 첫 종 신호의 다섯째 음이 0.75초 만에 왔다. v03에서는 다섯 음을 약 2.68초에 걸쳐 울리고 파수꾼의 선율과 주고받게 했다. 사용자의 발언과 편곡에 대한 추정은 각 장면 기록에 구분해 적었다. [마을](village/context.json) · [필드](field/context.json) · [던전](dungeon/context.json)

## 다시 렌더하고 수정하기

SynthDive 0.10.0 저장소 루트에서 실행한다. 첫 명령으로 최초 전투곡을 포함한 네 곡을 만든다. 네 번째 명령은 〈한 발 먼저〉 초판을 만든다. 다섯 번째와 여섯 번째 명령은 이후 편곡을 재현할 때 쓴다. 출력 위치를 바꾸려면 모든 명령에 같은 `--out` 경로를 지정한다.

```sh
python3 -m tidebell.compose
python3 -m tidebell.battle_v2
python3 -m tidebell.battle_v3
python3 -m tidebell.skirmish
python3 -m tidebell.skirmish_v2
python3 -m tidebell.skirmish_v3
```

전환, 동전 실험, 효과음은 위에서 만든 파일을 쓴다. 이어서 다음 순서로 실행한다.

```sh
python3 -m tidebell.village_entry
python3 -m tidebell.village_return
python3 -m tidebell.pickup_study
python3 -m tidebell.sfx
```

[초판](compose.py) · [두 번째 편곡](battle_v2.py) · [보스전](battle_v3.py) · [일반 전투 초판](skirmish.py) · [일반 전투 v02](skirmish_v2.py) · [일반 전투 v03과 전환](skirmish_v3.py)

일반 전투 초판 악보만 따로 확인할 때는 `python3 -m synthdive render tidebell/skirmish/output/05-skirmish.json -o output/skirmish-check.wav`를 실행한다. 다섯 장면의 전곡 WAV를 챕터가 있는 M4A로 변환할 때는 [챕터 정보](chapters.ffmeta)를 쓴다.

```sh
ffmpeg -i tidebell/output/Tidebell-five-v03.wav -i tidebell/chapters.ffmeta -map_metadata 1 -map_chapters 1 -c:a aac -b:a 256k -movflags +faststart tidebell/output/Tidebell-five-v03.m4a
```

일반 전투 v02와 v03에는 [EG-IPT v1](https://doi.org/10.5281/zenodo.15205644)의 Gibson SG 일렉 기타 단음과 팜 뮤트 녹음이 들어 있다. 게임에 넣을 때는 배포본의 `SynthDive-CREDITS.txt` 또는 저장소의 `synthdive/banks/CREDITS.txt`를 음원 출처와 함께 보관한다.

음색은 SynthDive의 합성기와 내장 단음 녹음을 사용했다. 현·목관·금관·팀파니는 [VSCO 2 CE](https://github.com/sgossner/VSCO-2-CE), 건반·하프·타악기는 [VCSL](https://github.com/sgossner/VCSL), 나일론 기타는 [FreePats Spanish Classical Guitar](https://github.com/freepats/spanish-classical-guitar), 핑거·피크 베이스는 [FreePats Electric Bass YR](https://github.com/freepats/electric-bass-YR), 첼로 스타카토는 [Karoryfer와 bigcat](https://github.com/sfzinstruments/karoryfer-bigcat.cello)에서 온 악기 뱅크다. 스네어 약음 등 추가 녹음 정보는 SynthDive 저장소의 `synthdive/banks/CREDITS.txt`와 `sources.json`에 있다.
