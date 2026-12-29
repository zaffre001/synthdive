[English](reference.en.md) · **한국어**

# SynthDive 레퍼런스

[← README](../README.ko.md)

AI 에이전트가 게임용 효과음과 배경음악을 설계하고 WAV로 렌더링하는 로컬 Python 엔진입니다. 에이전트가 자연어 요청을 프리셋이나 JSON 악보로 바꾸면 엔진이 음표와 합성 파라미터를 해석합니다. 내장 음원은 네트워크, API 키, 외부 파일 없이 쓸 수 있습니다. [WAV 샘플러](#wav-샘플러)로 로컬 파일이나 직접 녹음한 소리도 사용할 수 있습니다.

게임 음악을 의뢰받았다면 [작곡 에이전트 가이드](composition/README.md)에서 시작하세요. [장면별 음악 관습과 근거](composition/scenes.md)에는 필드·던전·전투 등에서 시도할 편곡과 예외가, [청취 피드백과 작업 기록](composition/feedback.md)에는 다음 작곡에 이어 쓸 예시와 양식이 있습니다.

한 게임의 여러 소리를 만들 때는 [프로젝트별 BGM·효과음 가이드](composition/project-audio.md)를 참고하세요. [《썰물의 종》의 기록](../tidebell/audio-context.json)은 채택한 음원, 여러 곡의 공통점, 효과음의 청취 실험을 구분해 둡니다.

새 곡을 쓸 때는 [선율과 코드 진행 직접 쓰기](composition/melody.md)를 참고하세요. [《창가 한 자리》의 악보](../examples/window_seat/score.py)에는 같은 네 음이 처음과 두 번째에 다르게 들리도록 쓴 과정이 담겨 있습니다. 선율만 고친 판과 화성만 고친 판을 따로 들을 수 있습니다.

## 빠른 시작

[일렉기타 제작 노트 다운로드](SynthDive-Guitar.docx)와 [풀밴드 세션 재현](#일렉기타-풀밴드-세션-재현)에서 태핑과 다이브밤을 넣은 완성본을 만들 수 있습니다. [페달과 레가토 예제](#일렉기타-페달과-레가토)에는 톤을 바꾸고 음을 이어 연주하는 방법이 있습니다.

Python 3.10 이상과 NumPy가 필요합니다. 저장소 루트에서 실행하세요. 설치하면 `python3 -m synthdive` 대신 `synthdive`도 쓸 수 있습니다.

```sh
python3 -m pip install -e .
python3 -m synthdive list
python3 -m examples.window_seat.score
python3 -m synthdive bgm edm -o output/edm.wav --score-out output/edm.json
python3 -m synthdive bgm bastion -o output/bastion.wav
python3 -m synthdive bgm trail --bars 8 -o output/trail.wav --score-out output/trail.json
python3 -m synthdive bgm nocturne --bars 8 -o output/nocturne.wav --score-out output/nocturne.json
python3 -m synthdive bgm grove --bars 8 -o output/grove.wav
python3 -m synthdive sfx pickup --seed 7 -o output/item.wav --score-out output/item.json
python3 -m synthdive bgm drift --bars 4 --bpm 88 -o output/drift.wav --score-out output/drift.json
python3 -m synthdive render output/drift.json -o output/edit.wav
python3 -m synthdive engrave output/drift.json -o output/drift.ly
python3 -m unittest discover -s tests -v
```

- 효과음은 choir_satb, choir_vowels, choir_pp, choir_messa, choir_forte, vocal_chop, choir, synth_vocal_chop, synth_choir, dx7_epianos, dx7_basses, dx7_bass, dx7_fx, dx7_epiano_1_hexter, dx7_epiano_bright_hexter, dx7_bass_1_hexter, dx7_brass_7_dexed, fm_basses, tx81z_bass, lately_bass_dexed, tx81z_init_ea1, tx81z_dirty_grand, tx81z_drums, tx81z_percussion, tx81z_fx, tx81z, tx81z_clavisynth, tx81z_fm_piano, tx81z_piano_1, vcsl_reeds, vcsl_flutes, vcsl_keys, vcsl_strings, vcsl_mbiras, vcsl_mallets, vcsl_drums, vcsl_effects, vsco_strings, vsco_winds, vsco_keys, vsco_bells, vsco_rhythm, vsco_effects, timbales, cowbell, claves, glockenspiel, wind_chimes, conga, quinto_techniques, bongo, cajon, tambourine, orchestral_triangle, shaker, timpani_techniques, concert_bass_drum, orchestral_cymbal, marimba_single_stroke, marimba_double_stroke, marimba_roll, marimba_dead_stroke, picking, guitar_ghost, power_chord, harp_glissando, harp_arpeggio, harp_harmonic, harp_mute, piano_sustain_pedal, piano_key_release, piano_pedal_noise, piano_glissando, wind_legato, wind_staccato, wind_vibrato, wind_flutter_tonguing, string_legato, string_staccato, string_tremolo, string_vibrato, snare_ghost, rimshot, flam, snare_roll, hi_hat, slap, pop, ghost_note, bend, palm_mute, tremolo_picking, long_slide, bass_slide, pinch, bass_pinch, pickup(획득), laser(발사), impact(충돌), jump(점프), confirm(선택) 중 하나를 고릅니다. click(버튼 달칵), toggle(누름·뗌), latch(문 걸쇠), gust(돌풍), surf(파도)도 고를 수 있으며, 실제 생활 녹음과 노이즈를 가공해 겹친 소리입니다.
- 배경음악은 sketch(선율과 화성 진행을 생성하는 피아노, 96 BPM), edm(보컬찹·콰이어, 128 BPM), future_bass(하프타임 드럼·보컬찹·콰이어, 150 BPM), blue_hour(DX7 베이스·일렉피아노·브라스·TX81Z 드럼, 96 BPM), fm_drive(FM 베이스 두 음색과 TX81Z 드럼, 120 BPM), nightbus(TX81Z·테너 색소폰·비브라폰·타악기, 102 BPM), clocktower(VSCO 현악·피콜로·건반·타악 합주, 114 BPM), lanterns(팀발레스·카우벨·클라베스와 글로켄슈필·윈드차임·하프·베이스, 108 BPM), plaza(콩가·봉고·카혼과 마림바·베이스, 104 BPM), boardwalk(손 타악기·마림바·피치카토, 112 BPM), bastion(오케스트라 타악기와 현악기, 116 BPM), raindrops(마림바 독주, 108 BPM), pick_solo(리드 기타 솔로와 풀밴드, 112 BPM), pick_band(더블 트래킹 기타·피크 베이스·드럼, 112 BPM), pick_riff(일렉기타 독주, 112 BPM), waterlily(하프 독주, 86 BPM), piano_study(페달 피아노, 84 BPM), windswept(관악 합주, 104 BPM), chamber(현악 합주, 92 BPM), backbeat(드럼과 슬랩 베이스, 106 BPM), pocket(슬랩 베이스, 106 BPM), overdrive(일렉기타 액션 루프, 116 BPM), afterglow(긴 잔향, 82 BPM), electric(일렉기타와 베이스, 94 BPM), legato(기타와 베이스, 94 BPM), trail(스트링과 밴드, 100 BPM), nocturne(피아노 독주, 76 BPM), grove(피아노·하프·마림바, 102 BPM), drift(신스 탐색, 88 BPM), pursuit(신스 추격, 132 BPM) 중 하나를 고릅니다. 재즈·블루스·팝·록과 전곡 편곡은 아래 표에서 고르세요. 모든 프리셋은 4/4박자입니다.
- WAV는 48 kHz, 16비트 스테레오입니다. BGM은 파일 전체를 반복 재생하도록 게임에서 설정하세요. 루프 메타데이터는 삽입하지 않습니다. 출력 경로가 같으면 덮어씁니다.
- 음표와 이펙트를 최대 4개 스레드에서 렌더링하며, 스레드 수가 달라도 결과는 같습니다. 여러 곡을 동시에 렌더링하거나 메모리를 아끼려면 환경 변수 `SYNTHDIVE_WORKERS=1`을 지정하세요. 1–64를 쓸 수 있습니다.

### PyPI로 설치했을 때의 녹음 뱅크

저장소를 내려받아 설치했다면 녹음 뱅크가 모두 들어 있으므로 이 절은 건너뛰세요. `pip install synthdive`로 설치한 엔진에는 1.5 GB인 녹음 뱅크 88개가 빠져 있습니다. 합성 음색은 바로 쓸 수 있고, 피아노·현악·합창·드럼 같은 녹음 악기는 뱅크를 내려받아야 합니다.

```sh
synthdive banks status                        # 없는 뱅크와 용량
synthdive banks install --all                 # 전부 받기
synthdive banks install piano strings         # 이름으로 골라 받기
synthdive bgm nocturne --fetch -o nocturne.wav  # 이 렌더에 필요한 뱅크만 받기
```

뱅크가 없으면 렌더는 받을 명령을 적은 오류로 끝납니다. 뱅크는 `~/.synthdive/banks`에 저장하며, 다른 위치를 쓰려면 환경 변수 `SYNTHDIVE_BANKS`에 폴더를 지정하세요. 내려받은 파일은 체크섬을 확인한 뒤에 저장합니다.

## 전곡과 짧은 연주 비교

아래의 BGM 35종은 마디 수를 생략하면 전곡을 만듭니다. 별도의 피아노 초안 생성기 `sketch`는 기본 8마디이며 1~32마디를 지정할 수 있습니다. [구간별로 들어 보기](../examples/song_form/README.md)에서 비교판을 만들고, [작곡 가이드](composition/README.md#form)에서 전환을 설계하는 방법을 확인하세요.

| 프리셋 | 기본 마디 수 | 전개 |
| --- | ---: | --- |
| `edm` | 48 | 도입 4 → 벌스 8 → 빌드 4 → 드롭 8 → 브리지 8 → 빌드 4 → 변형 드롭 8 → 연결 4 |
| `future_bass` | 48 | 벌스 8 → 빌드 4 → 드롭 8 → 보컬 여운 4 → 브리지 8 → 빌드 4 → 변형 드롭 8 → 연결 4 |
| `bastion`, `chamber`, `windswept`, `clocktower` | 32 | 주제 → 발전 → 중간부 → 재현, 각 8마디 |
| `jazz` (132 BPM) | 32 | 색소폰 A → 비브라폰 A′ → 뮤트 트럼펫 B → 합주 A″ |
| `blues` (96 BPM) | 36 | 12마디 셔플 세 번. 기타 주제 → 피아노 솔로 → 기타와 피아노 |
| `jpop` (120 BPM) | 40 | 도입 4 → 벌스 8 → 프리코러스 4 → 후렴 8 → 브리지 8 → 후렴 변주 8 |
| `britpop` (90 BPM) | 40 | 벌스 8 → 프리코러스 4 → 후렴 8 → 중간부 8 → 후렴 변주 8 → 연결 4 |
| `jrock` (180 BPM) | 64 | 도입 4 → 벌스 8 → 프리코러스 4 → 후렴 8 → 간주 4 → 벌스 4 → 프리코러스 4 → 후렴 8 → 브레이크 4 → 기타 솔로 4 → 마지막 후렴 8 → 연결 4 |
| `britrock` (128 BPM) | 40 | 리프 4 → 벌스 8 → 후렴 8 → 브레이크 4 → 빌드 4 → 후렴 변주 8 → 연결 4 |
| `drift`, `waterlily`, `afterglow` | 32 | 도입 4 → 주제 8 → 중간부 8 → 재현 8 → 연결 4 |
| `nocturne`, `grove`, `piano_study`, `legato`, `electric` | 32 | 주제 → 변주 → 중간부 → 재현, 각 8마디 |
| `raindrops`, `boardwalk`, `plaza`, `lanterns`, `pocket`, `backbeat` | 32 | 주제 8 → 응답 4 → 브레이크 4 → 브리지 8 → 재현 8 |
| `pursuit`, `fm_drive`, `overdrive`, `pick_riff`, `pick_band`, `pick_solo` | 32 | 리프 8 → 후렴 8 → 브레이크 4 → 빌드 4 → 복귀 8 |
| `nightbus`, `blue_hour` | 32 | 주제 → 솔로 → 브리지 → 주제 변형, 각 8마디 |
| `trail` | 32 | 벌스 → 후렴 → 브리지 → 벌스 변형, 각 8마디 |

- `--bars`로 1마디부터 표의 기본 길이까지 지정합니다. 1~11마디는 짧은 연주입니다. 이전 29종의 8마디 연주는 `--bars 8` 또는 `preset("edm", bars=8)`처럼 선택합니다. 제이팝·브릿팝·제이락·브릿락은 [각 곡의 후렴](../examples/song_form/README.md#band)을 짧은 연주에 사용합니다. 일렉기타는 짧은 연주에도 새 앰프 기본음을 씁니다. **12마디 이상은 같은 길이를 지정해도 이전 악보와 달라집니다.** 기존에 저장한 JSON은 `render`로 그대로 재생할 수 있습니다.
- 12마디부터는 구간별로 악절을 덜어냅니다. 4마디 단위에 못 미치는 나머지는 앞에 둡니다. 블루스는 12마디 단위로 주제와 솔로를 배치합니다.
- 전체 시간은 120초까지입니다. 느린 `--bpm`만 지정하면 제한 안에 들어오는 4마디 단위로 줄입니다. 마디 수도 지정하면 그대로 적용하고 한도를 넘을 때 오류를 냅니다.
- `list`의 `bgm_forms`는 기본 구간별 마디 수이고, 전곡과 축약 편곡을 만든 `bgm` 명령의 `section_bars`는 실제 구간별 마디 수입니다. `--score-out`에는 음표와 파트를 직접 편집할 수 있는 기존 형식의 악보를 저장합니다.

## 음원 라이선스와 크레딧

내장 음원 대부분은 CC0이거나 조건 없이 쓸 수 있어 결과물에 아무 표기도 필요 없습니다. 아래 주법과 음색에만 CC BY 녹음이 들어 있고, 이를 쓴 WAV를 게임에 넣어 배포할 때는 출처를 표기해야 합니다. 비상업·동일조건·변경금지 조건이 붙은 음원은 없습니다.

| 표기가 필요한 사용 | 출처 | 라이선스 |
| --- | --- | --- |
| `electric_guitar`의 피킹이 아닌 단음, `palm_mute`·`bend`·`tremolo_picking`, 기타의 `hammer_on`·`pull_off`·`slide`·`tap`, 베이스의 `pull_off` | EG-IPT v1 | CC BY 4.0 |
| 베이스의 `hammer_on` | Project16 | CC BY 3.0 |
| 베이스의 `pinch_harmonic` | n_audioman | CC BY 4.0 |
| `strings`의 `legato` | xserra, MTG Good-sounds | CC BY 4.0, 3.0 |
| 관악기의 `legato`, 호른·플루트·오보에의 `flutter_tonguing` | MTG Good-sounds, TaranP, CBFdataset | CC BY 3.0, 4.0 |
| 피아노의 `key_release`와 페달을 밟은 음의 건반 해제음 | Salamander Grand Piano v3 | CC BY 3.0 |
| 하프의 `glissando` 일부 테이크와 `pitches` 없는 `arpeggio` | everythingsounds, designerschoice, dobroide | CC BY 4.0 |
| 성부별 합창과 들숨, `choir_satb`와 발성별 변형 | VocalSet | CC BY 4.0 |
| 콩가의 `heel`·`tip`·`flam` | ramjac | CC BY 4.0 |

렌더할 때마다 실제로 쓴 녹음만 판별합니다.

- 렌더 보고서의 `attribution_required`가 `false`이면 표기할 것이 없습니다.
- `true`이면 `attributions`에 표기 문구가, `licenses`에 해당 라이선스가 나오고, WAV 옆에 `이름.credits.txt`가 생깁니다. 이 파일의 문구를 게임의 크레딧 화면이나 동봉 문서에 넣으세요. 제작자, 원본 주소, 라이선스, SynthDive의 편집 사실이 들어 있습니다.
- 같은 경로에 표기가 필요 없는 소리를 다시 렌더하면 SynthDive가 만든 이전 크레딧 파일은 지웁니다.
- 크레딧을 넣을 수 없는 프로젝트라면 `--cc0-only`를 붙이세요. 표기가 필요한 녹음을 쓰는 악보는 오류로 거부하고 파일을 쓰지 않습니다. Python에서는 `render(score, path, cc0_only=True)`입니다.

```sh
python3 -m synthdive bgm overdrive --bars 4 -o output/overdrive.wav      # output/overdrive.credits.txt 생성
python3 -m synthdive bgm pick_riff --bars 4 --cc0-only -o output/riff.wav
python3 -m synthdive render output/drift.json --cc0-only -o output/edit.wav
```

한 게임의 소리를 여러 개 만들었다면 `credits` 명령으로 크레딧을 하나로 합칩니다. 폴더를 주면 그 아래의 `.credits.txt`를 모두 읽어 같은 출처는 한 번만 남깁니다.

```sh
python3 -m synthdive credits output -o output/CREDITS-audio.txt
```

- 결과 JSON의 `sources`에 출처별 표기 문구(`text`), 라이선스, 그 녹음을 쓴 WAV 목록(`files`)이 나옵니다. `-o`를 주면 표기 문구만 모은 텍스트 파일을 씁니다.
- 폴더 대신 `.credits.txt` 파일을 직접 나열할 수도 있고, 폴더와 파일을 섞어도 됩니다.
- 크레딧 파일이 없는 WAV는 표기할 것이 없는 소리이므로 목록에 나오지 않습니다. 이 기능이 생기기 전에 렌더한 WAV는 크레딧 파일이 없으니 다시 렌더하세요.
- 표기할 출처가 하나도 없으면 `attribution_required`가 `false`이고 파일을 쓰지 않습니다. 이전에 이 명령으로 만든 같은 경로의 파일은 지웁니다.

`python3 -m synthdive list`의 `attribution_sources`에서 출처별 라이선스와 해당 주법을 확인할 수 있습니다. 판별 대상은 내장 음원입니다. [WAV 샘플러](#wav-샘플러)로 불러온 파일의 라이선스는 직접 확인하세요. 전체 출처와 편집 내역은 [CREDITS.txt](../synthdive/banks/CREDITS.txt)에 있으며 렌더 보고서의 `credits`가 그 경로입니다.

## EDM과 퓨처베이스의 보컬찹과 콰이어

`edm`은 128 BPM의 매 박 킥과 엇박 베이스, `future_bass`는 150 BPM의 하프타임 스네어와 킥 뒤에 부풀어 오르는 신스 화음을 씁니다. 드롭 안의 4·8마디에서 신스 화음을 쉬고 콰이어가 앞으로 나옵니다. 보컬만 들어 보려면 `sfx` 뒤에 아래 표의 악기 이름을 넣으세요. 음원은 패키지에 들어 있습니다.

```sh
python3 -m synthdive sfx vocal_chop -o examples/vocals/output/vocal_chop.wav --score-out examples/vocals/output/vocal_chop.json
python3 -m synthdive sfx choir -o examples/vocals/output/choir.wav --score-out examples/vocals/output/choir.json
python3 -m synthdive bgm edm --bars 8 -o examples/vocals/output/edm.wav --score-out examples/vocals/output/edm.json
python3 -m synthdive bgm future_bass --bars 8 -o examples/vocals/output/future_bass.wav --score-out examples/vocals/output/future_bass.json
```

| `voice` | `articulation`과 지원 음역 | 쓰임새 |
| --- | --- | --- |
| `vocal_chop` | `da`(기본)·`eh` C3–C6, `air` C4–C6, `ah` C2–C5 | 여성 보컬의 자음이 있는 음절, 짧은 모음, 가벼운 고음과 남성 보컬의 ‘아’. `ah`는 같은 원음의 녹음 4개를 순서대로 돌려 씁니다. |
| `choir` | `mixed`(기본) C2–C6 | 한 음마다 가까운 음역의 독창 녹음 6개를 좌우로 겹칩니다. 저음과 고음 끝에서는 한 가수의 여러 테이크를 씁니다. 화음을 내려면 같은 `at`에 음표를 여러 개 적으세요. |
| `synth_vocal_chop` | `ah`(기본), `eh`, `ee`, `oh`, `oo`, `ya`, `hey`, `woah` C2–C7 | 모음의 공명 주파수를 움직이며 합성합니다. `end_pitch`로 음을 미끄러뜨릴 수 있습니다. |
| `synth_choir` | `ah`(기본), `eh`, `ee`, `oh`, `oo` C2–C6 | 음정과 비브라토가 조금씩 다른 여섯 목소리를 합성합니다. |

`pitch`는 음명 또는 Hz, `velocity`는 1–127입니다. 녹음 음역을 벗어나면 지원 범위 안에서 가까운 녹음을 이조합니다. 녹음판의 `duration`을 생략하면 한 번 재생합니다. 길게 지정해도 찹은 원음 끝에서 멈추고 콰이어는 음의 중간을 반복해 유지합니다. 기본 `release`는 찹 0.028초, 콰이어 0.48초입니다.

합성판 두 악기는 `duration`이 필요합니다. `formant_shift`는 음높이를 유지하고 공명만 -12~12반음 옮깁니다. 음수면 굵어지고 양수면 가벼워집니다. `breath`는 숨소리의 양으로 0~1, 기본 0.25입니다. 두 필드는 파트 레이어에도 지정할 수 있습니다. 기본 `attack`은 합성 찹 0.004초, 합성 콰이어 0.115초입니다.

```json
{
  "kind": "bgm", "bpm": 150, "length": 4, "room": 0.16,
  "events": [
    {"voice":"choir", "pitch":"G3",  "duration":3.7, "gain":0.4},
    {"voice":"choir", "pitch":"Bb3", "duration":3.7, "gain":0.4},
    {"voice":"choir", "pitch":"D4",  "duration":3.7, "gain":0.4},
    {"voice":"vocal_chop", "at":0.5,  "pitch":"Bb4", "duration":0.5, "articulation":"air"},
    {"voice":"vocal_chop", "at":1.25, "pitch":"G4",  "duration":0.2, "articulation":"da"},
    {"voice":"vocal_chop", "at":1.5,  "pitch":"G4",  "duration":0.2, "articulation":"eh"},
    {"voice":"synth_vocal_chop", "at":2.5, "pitch":"F4", "end_pitch":"G4", "duration":0.6,
     "articulation":"ya", "formant_shift":2, "breath":0.4}
  ]
}
```

두 BGM 악보의 `chops`는 녹음 찹에 핑퐁 딜레이를 걸고, `reply`는 합성 찹으로 응답합니다. `voices`는 녹음 콰이어에 합성 ‘오’를 덧댑니다. 녹음만 남기려면 `events`에서 `part`가 `reply`인 음표를 빼고 `parts.voices.layers`에서 `synth_choir` 레이어를 빼세요. 직접 녹음한 음절을 쓰려면 [WAV 샘플러](#wav-샘플러)의 `start`, `end`, `root`로 구간과 원음을 지정할 수 있습니다.

[owstu가 부른 단음 44개](https://freesound.org/people/owstu/packs/28504/)의 고음질 MP3 미리듣기와 [Karoryfer Samples의 Hadzi-Fia 튜토리얼](https://github.com/sfzinstruments/legato_vocal_tutorial)의 짧은 음 92개와 지속음 23개를 사용했습니다. 두 자료의 해당 녹음은 [CC0](https://creativecommons.org/publicdomain/zero/1.0/)입니다. 렌더 보고서의 `vocal_takes`로 [음원별 출처](../synthdive/banks/vocal.json)를 조회할 수 있습니다. [뱅크 재생성 방법](../synthdive/banks/CREDITS.txt) · [시안과 청취 기록](../examples/vocals/context.json)

## 혼성 합창 · 와, 오, 아, 우

[검은 성문 V4 · 음색 비교와 보스전 악보](../examples/choir/TONES.md)에서 기존 합창, 피아니시모, 메사 디 보체, 포르테를 비교할 수 있습니다. 네 성부 이름 뒤에 `_pp`, `_messa`, `_forte`를 붙이세요. 예를 들어 `choir_bass_forte`는 강한 베이스, `choir_alto_pp`는 여린 알토입니다. 새 음색의 녹음 구간과 사용한 가수는 [choir_tones.json](../synthdive/banks/choir_tones.json)에 있습니다.

[《검은 성문》과 성부별 연주판](../examples/choir/README.md)에는 무반주 보스전 예시와 네 성부의 짧고 긴 발성이 있습니다. 첫 두 명령으로 발음과 화음을 비교하고, 마지막 명령으로 `examples/choir/output/v2/`에 개별 WAV 40개와 악보, 연주판을 만듭니다.

```sh
python3 -m synthdive sfx choir_vowels -o output/sections.wav
python3 -m synthdive sfx choir_satb -o output/choir.wav --score-out output/choir.json
python3 -m examples.choir.render
```

| 성부 | `voice` 또는 단독 `sfx` | 음역 |
| --- | --- | --- |
| 베이스 | `choir_bass` | D2–A3 |
| 테너 | `choir_tenor` | C3–A4 |
| 알토 | `choir_alto` | F3–D5 |
| 소프라노 | `choir_soprano` | C4–A5 |

`articulation`은 `wa`(와), `o`(오), `a`(아, 기본값), `u`(우) 중에서 고릅니다. `choir_octaves`는 F4–A5의 소프라노 음을 적으면 테너와 알토가 한 옥타브 아래, 베이스가 두 옥타브 아래를 받칩니다.

```json
{
  "kind": "sfx", "length": 5, "room": 0.33, "reverb_seconds": 2.6,
  "events": [
    {"voice": "choir_bass", "pitch": "D3", "articulation": "o", "duration": 0.4},
    {"part": "choir_octaves", "pitch": "A4", "articulation": "wa", "at": 0.65, "duration": 2}
  ]
}
```

성부마다 여섯 명의 목소리를 겹치고, 다섯 기준음에서 각각 두 테이크를 번갈아 재생합니다. 들숨은 음높이 없이 `{"voice": "choir_breath", "gain": 0.11}`로 따로 넣습니다. 긴 음표는 첫 발음 뒤의 모음만 반복합니다. [VocalSet v1.2](https://zenodo.org/records/1442513)의 개인별 모음 녹음을 이조해 겹쳤으며 ‘와’는 ‘우·오·아’를 이어 만들었습니다. 배포할 때 [CC BY 4.0 크레딧](../synthdive/banks/CREDITS.txt)을 포함하세요. 렌더 결과의 `choir_takes`를 [원본 구간 목록](../synthdive/banks/choir.json)과 대조할 수 있습니다.

## 게임 스타일별 효과음

[같은 여섯 동작을 세 스타일로 비교](../examples/sfx_styles/README.md)할 수 있습니다. 저장소 루트에서 다음 명령을 실행하면 마지막 줄이 오프라인 비교판 `examples/sfx_styles/output/SynthDive-SFX.html`과 전체 음원 묶음을 만듭니다.

```sh
python3 -m synthdive sfx attack --style cartoon --seed 7 -o output/swing.wav
python3 -m synthdive sfx attack --style realistic --seed 7 -o output/blade.wav
python3 -m synthdive sfx attack --style sci-fi --seed 7 -o output/blast.wav
python3 -m examples.sfx_styles.render
```

`--style`은 메뉴 이동 `move`, 선택 `confirm`, 취소 `cancel`, 아이템 획득 `pickup`, 공격 `attack`, 피격 `hurt`에 적용합니다. `confirm`과 `pickup`은 생략하면 기존 소리를 냅니다. 나머지 네 동작에는 스타일을 지정하세요. `list`의 `sfx_styles`에서 조합을 확인할 수 있습니다. Python에서는 `preset("attack", seed=7, style="sci-fi")`로 편집 가능한 악보를 받습니다.

[《궤도 7호》](../examples/orbit7/README.md)에서 같은 SF 장비의 카툰풍과 실사풍을 들어 볼 수 있습니다. `python3 -m examples.orbit7.render`로 비교판과 음원을 만든 뒤 `examples/orbit7/output/Orbit7-Helmet.html`을 여세요.

## Yamaha DX7 베이스와 일렉피아노

`dx7_epianos`는 같은 건반을 약·중·강으로 치고 아르페지오와 화음을 들려줍니다. 0초에 E. Piano 1, 약 7초에 밝은 변형이 나옵니다. 두 음색 모두 [FreePats의 Hexter 재현판](https://freepats.zenvoid.org/ElectricPiano/synthesized-piano.html)입니다. 일렉피아노의 CC0 실기 단음은 확인하지 못했습니다.

`dx7_basses`는 [oceansonmars가 DX7으로 표기한 단음](https://freesound.org/people/oceansonmars/packs/39764/)을 먼저 재생하고, 약 5.2초에 [Hexter의 BASS 1 재현판](https://freepats.zenvoid.org/Synthesizer/synth-bass.html)으로 같은 리프를 반복합니다. `blue_hour`는 두 일렉피아노와 Freesound 베이스, 짧은 브라스, TX81Z 드럼이 함께 연주하는 96 BPM 루프입니다.

| voice 또는 개별 sfx 프리셋 | 출처 | 음역 또는 주법 | 샘플 수 |
| --- | --- | --- | ---: |
| `dx7_bass` | Freesound, DX7Bass | C1–G3 | 11 |
| `dx7_fx` | Freesound, DX7 가공 녹음 | [flange](https://freesound.org/people/9voltplasma/sounds/721535/), [echo](https://freesound.org/people/cottager/sounds/90059/) | 2 |
| `dx7_epiano_1_hexter` | Hexter, E. Piano 1 | E♭1–D7 | 36 |
| `dx7_epiano_bright_hexter` | Hexter, 밝은 일렉피아노 | D1–G7 | 12 |
| `dx7_bass_1_hexter` | Hexter, BASS 1 | E1–E6 | 9 |
| `dx7_brass_7_dexed` | [Dexed, BRASS 7](https://freepats.zenvoid.org/Synthesizer/synth-brass.html) | C2–E7 | 10 |

`dx7_bass`의 원본은 B♭1–A♭2 구간의 반음별 녹음입니다. 저음의 움직임은 유지하면서 기준음을 보정하고 바깥 음역은 가장 가까운 샘플로 연주합니다. 제작자는 구체적인 패치 번호나 녹음 경로를 명시하지 않았습니다. `dx7_fx`는 고정된 효과음이라 `pitch` 없이 `articulation`으로 선택합니다.

`dx7_epiano_1_hexter`는 원본 SFZ에 따라 `velocity` 1–69, 70–109, 110–127에서 각각 다른 녹음을 고릅니다. 기본 릴리스는 0.4초이며 밝은 일렉피아노는 1.9초입니다. 일렉피아노와 베이스는 녹음 길이만큼 자연스럽게 감쇠합니다. 브라스는 `duration`이 길면 음의 중간 구간만 반복하고 건반을 놓으면 음역에 따라 0.2–0.5초 동안 감쇠합니다. `release`로 이 시간을 직접 지정할 수 있습니다.

```sh
python3 -m synthdive sfx dx7_epianos -o output/dx7_epianos.wav --score-out output/dx7_epianos.json
python3 -m synthdive sfx dx7_basses -o output/dx7_basses.wav --score-out output/dx7_basses.json
python3 -m synthdive bgm blue_hour --bars 8 -o output/blue_hour.wav --score-out output/blue_hour.json
```

```json
{
  "kind": "sfx", "length": 3,
  "events": [
    {"voice": "dx7_bass", "pitch": "C2", "duration": 0.64, "velocity": 98},
    {"voice": "dx7_epiano_1_hexter", "pitch": "E4", "duration": 0.8, "velocity": 64},
    {"voice": "dx7_epiano_1_hexter", "pitch": "G4", "at": 0.16, "duration": 0.64, "velocity": 85},
    {"voice": "dx7_epiano_bright_hexter", "pitch": "D5", "at": 0.5, "duration": 0.6, "velocity": 82}
  ]
}
```

`python3 -m synthdive list`는 Freesound 녹음을 `dx7_patches`에, 소프트웨어 재현판을 `dx7_recreations`에 구분해 보여 줍니다. `dx7_articulations`와 `midi_ranges`에 주법과 음역이 나옵니다. 렌더 보고서의 `dx7_takes`로 [녹음 목록](../synthdive/banks/dx7.json)에서 원본 경로와 제작 방식을 찾을 수 있습니다. [CC0 출처와 준비 방법](../synthdive/banks/CREDITS.txt)에 맞춰 원본을 모은 다음 `python3 tools/build_dx7.py /path/to/source`로 다시 빌드하세요.

## TX81Z 베이스와 드럼, Lately Bass 재현판

`fm_basses`는 두 베이스로 같은 구절을 연주합니다. **0.08초부터** TX81Z·EA-1 실기 녹음을 겹친 `tx81z_bass`가 나오고 **4.58초부터** FreePats의 `lately_bass_dexed`가 나옵니다. `fm_drive`는 120 BPM, 4마디 기준 8초짜리 게임 루프입니다. 드럼과 코드는 그대로 두고 두 마디마다 베이스를 바꿉니다.

```sh
python3 -m synthdive sfx fm_basses -o output/fm_basses.wav --score-out output/fm_basses.json
python3 -m synthdive sfx lately_bass_dexed -o output/lately_bass_dexed.wav
python3 -m synthdive sfx tx81z_bass -o output/tx81z_bass.wav
python3 -m synthdive bgm fm_drive --bars 4 -o output/fm_drive.wav --score-out output/fm_drive.json
```

| 악보의 필드 | 이름 | 음역 또는 구성 | 음원 |
| --- | --- | --- | --- |
| `part` | `tx81z_bass` | C1–C4 | 아래 두 실기 음색에 짧은 릴리스를 준 SynthDive 베이스 |
| `voice` | `tx81z_init_ea1` | C1–C6, 40개 | [Innit FM-Analog Combo](https://freesound.org/people/Anillogic/packs/7676/), 코러스와 디스토션 |
| `voice` | `tx81z_dirty_grand` | C1–C5, 33개 | [Dirty Grand Piano](https://freesound.org/people/Anillogic/packs/7674/), FM 피아노와 아날로그 오실레이터 |
| `voice` | `tx81z_drums` | 23개 | 킥 3종, 스네어 9종, 하이햇 2종, 탐 9종 |
| `voice` | `tx81z_percussion` | 16개 | 아고고, 팀발레스, 공, 팀파니, 튜브 벨 등 |
| `voice` | `tx81z_fx` | 15개 | 알람, 헬리콥터, 레이싱카, 우주 통신 등 |
| `voice` | `lately_bass_dexed` | A0–G7, 11개 | [Yingchun Soul과 FreePats의 Dexed 재현판](https://freepats.zenvoid.org/Synthesizer/synth-bass.html) |

실기 음색 두 개는 Anillogic이 TX81Z를 Korg EA-1에 통과시켜 MPC에 녹음한 단음입니다. Freesound의 고음질 MP3 미리듣기를 사용했습니다. 같은 건반의 녹음이 여럿이면 순서대로 재생합니다. [Frequency 303의 드럼과 효과음](https://www.frequency303.com/samples/tx81z-drums/)은 TX81Z의 D 뱅크와 추가 패치에서 녹음했습니다. `lately_bass_dexed`는 소프트웨어로 재현한 Lately Bass입니다. 원본 SFZ가 정한 키 구간을 따르며 반복 없이 감쇠하고 기본 릴리스는 0.2초입니다.

```json
{
  "kind": "sfx", "length": 2.5,
  "events": [
    {"part": "tx81z_bass", "pitch": "E1", "duration": 0.38, "velocity": 100},
    {"voice": "tx81z_drums", "articulation": "kick_compressed"},
    {"voice": "tx81z_drums", "articulation": "snare_1_low", "at": 0.5},
    {"voice": "lately_bass_dexed", "pitch": "E1", "at": 1, "duration": 0.38, "velocity": 100},
    {"voice": "tx81z_percussion", "articulation": "agogo_c", "at": 1.5}
  ]
}
```

각 표의 이름을 그대로 `sfx` 명령에 넣으면 개별 데모를 들을 수 있습니다. 드럼·타악기·효과음은 `pitch` 없이 `articulation`으로 선택합니다. 긴 효과음은 `duration`을 생략하고 프로젝트 길이를 충분히 주면 끝까지 들립니다. `python3 -m synthdive list`에서 `fm_articulations`와 `midi_ranges`를 확인하세요. `tx81z_patches`에는 VCSL의 세 패치와 실기 녹음 음색 다섯 개만 표시합니다.

렌더 보고서의 `fm_takes`는 [FM 녹음 목록](../synthdive/banks/fm.json)의 키입니다. [CC0 출처와 준비 방법](../synthdive/banks/CREDITS.txt)에 따라 원본을 모아 `python3 tools/build_fm.py /path/to/source`로 뱅크를 다시 만들 수 있습니다.

## VCSL 악기와 TX81Z

[Versilian Community Sample Library](https://github.com/sgossner/VCSL/tree/7f9e4b50cf48d03092cbcb8091c77bc67cd81409)의 CC0 녹음으로 음색 46종을 추가했습니다. 악기와 주법 조합은 114개입니다. 단음과 연주 동작 1,599개에 별도 릴리스 녹음 369개를 연결했습니다.

### TX81Z 세 음색 비교

`tx81z` 데모는 같은 음을 약·중·강으로 세 번 치고, 짧은 선율과 화음을 연주합니다. 세 음색의 시작 시각은 각각 약 0초, 5초, 10초입니다. 표의 `voice`를 효과음 프리셋 이름으로 쓰면 한 음색씩 들을 수 있습니다.

| 원본 패치 | voice | 실제 음역 | 녹음 수 | 기본 릴리스 |
| --- | --- | --- | ---: | ---: |
| Clavisynth | `tx81z_clavisynth` | C2–C8 | 57 | 0.065초 |
| FM Piano | `tx81z_fm_piano` | C0–C7 | 66 | 0.84초 |
| Piano 1 | `tx81z_piano_1` | C1–C8 | 65 | 0.48초 |

[VCSL의 TX81Z 폴더](https://github.com/sgossner/VCSL/tree/7f9e4b50cf48d03092cbcb8091c77bc67cd81409/Electrophones/TX81Z)에 공개된 사용자 패치 세 개를 하드웨어에서 녹음한 소리입니다. 엔진은 녹음의 음역과 배음을 유지하고, 가장 가까운 기준음을 골라 반음 사이를 채웁니다. `velocity`는 1–53, 54–94, 95–127에서 녹음을 바꾸며 각 구간 안에서도 음량이 달라집니다. Piano 1의 원본 `C0_vl1`은 FM Piano의 `C7_vl3`과 파형이 같아 제외했습니다. 기준음 C1의 약타에는 C1 중간 세기 녹음을 낮은 음량으로 씁니다.

```sh
python3 -m synthdive sfx tx81z -o output/tx81z.wav --score-out output/tx81z.json
python3 -m synthdive sfx tx81z_fm_piano -o output/tx81z_fm_piano.wav
python3 -m synthdive bgm nightbus --bars 8 -o output/nightbus.wav --score-out output/nightbus.json
```

`nightbus`는 102 BPM의 8마디 주제로 시작합니다. Clavisynth가 짧은 베이스를, FM Piano가 화음을, Piano 1과 테너 색소폰이 번갈아 선율을 연주합니다. `part`에 `tx81z_split`을 지정하면 C2–B2에는 Clavisynth가, C3–C7에는 좌우로 배치한 두 피아노가 함께 울립니다.

```json
{
  "kind": "sfx", "length": 3.1,
  "events": [
    {"part": "tx81z_split", "pitch": "D2", "duration": 0.36, "velocity": 97},
    {"part": "tx81z_split", "pitch": "F4", "at": 0.28, "duration": 0.83, "velocity": 76},
    {"part": "tx81z_split", "pitch": "A4", "at": 0.34, "duration": 0.77, "velocity": 72},
    {"voice": "tx81z_piano_1", "pitch": "E5", "at": 0.91, "duration": 1.1, "release": 0.8}
  ]
}
```

### 악기군별 데모

`python3 -m synthdive sfx vcsl_reeds -o output/vcsl_reeds.wav`처럼 실행합니다. 각 행은 데모에 음색이 나오는 순서입니다.

| 프리셋 | 악기 | 녹음 수 |
| --- | --- | ---: |
| `vcsl_reeds` | 테너 색소폰, 삭셀로, C조·F조·크로매틱 하모니카 | 269 |
| `vcsl_flutes` | 소프라노·알토·테너·베이스 리코더, 소형·일반 오카리나 | 185 |
| `vcsl_keys` | 영국·플랑드르·프랑스·이탈리아 하프시코드, 야마하 업라이트, 르네상스 오르간 | 324 |
| `vcsl_strings` | 포크 하프, 스트럼스틱, 프살테리, 단짜인 단음과 글리산도 | 256 |
| `vcsl_mbiras` | 케냐·탄자니아 칼림바, 마벰베·냐마로파 음계의 음비라, 늉가늉가 | 103 |
| `vcsl_mallets` | 발라폰, 비브라폰, 핸드차임, 튜블러 글로켄슈필, 와인잔, 네팔 핸드벨 | 161 |
| `vcsl_drums` | 프레임 드럼, 다르부카, 로프 스네어, 우드블록, 손뼉 | 90 |
| `vcsl_effects` | 디저리두, 오션 드럼, 볼 휘슬, 기차 호루라기, 사이렌 휘슬 | 23 |

`python3 -m synthdive list`의 `tx81z_patches`, `vcsl_articulations`, `articulation_midi_ranges`에서 음색 이름, 주법, 주법별 음역을 확인하세요. 첫 주법이 기본값입니다. 예를 들어 `tenor_sax`는 `sustain`, `vibrato`, `staccato`를, `vibraphone`은 `soft`, `hard`, `bowed`를 지원합니다. `dan_tranh_gliss` 같은 고정된 연주 동작에는 `pitch`를 생략합니다.

`duration`을 생략하면 뱅크에 저장된 길이만큼 재생합니다. `duration`을 적으면 `release`로 잔향 길이를 초 단위로 조절할 수 있습니다. 긴 관악기 지속음은 중간 구간을 겹쳐 이어 붙입니다. 하모니카, 오카리나, 하프시코드, 야마하 업라이트와 와인잔은 대응하는 릴리스 파일이 있을 때 그 녹음을 음 끝에 재생합니다. 야마하 업라이트는 기존 Upright No. 1을 VCSL에서 다시 편집한 버전입니다.

렌더 보고서의 `vcsl_takes`를 [녹음 목록](../synthdive/banks/vcsl.json)에서 찾으면 원본 파일 경로와 기준음, 강도, 조율값을 확인할 수 있습니다. [음원 출처와 편집 내역](../synthdive/banks/CREDITS.txt)에 명시한 버전의 VCSL을 준비하고 FFmpeg가 설치된 환경에서 `python3 tools/build_vcsl.py /path/to/VCSL`을 실행하면 뱅크를 다시 만들 수 있습니다.

## VSCO 2 CE 추가 악기

[Versilian Studios의 VSCO 2 Community Edition](https://github.com/sgossner/VSCO-2-CE/tree/440300901dfe9275fd84e0b7763af1f8443ae62e)에서 실연 WAV 1,207개를 골라 30개 음색과 77개 주법으로 구성했습니다. 같은 저장소의 `VSCO 1 Percussion` 폴더도 포함합니다. 새 뱅크는 합계 약 278 MB로 설치 후 오프라인에서 사용할 수 있습니다.

### 데모 듣기

| 효과음 프리셋 | 연주 순서 | 녹음 수 |
| --- | --- | ---: |
| `vsco_strings` | 독주 바이올린, 바이올린·비올라·첼로 섹션, 독주 콘트라베이스 | 744 |
| `vsco_winds` | 피콜로, 뮤트 호른, 스트레이트·하먼 뮤트 트럼펫 | 59 |
| `vsco_keys` | 업라이트 피아노 두 대, 파이프 오르간의 두 음색과 페달 건반 | 211 |
| `vsco_bells` | 실로폰, 튜블러 벨, 핑거 심벌, 벨 트리, 슬레이 벨, 아고고 | 45 |
| `vsco_rhythm` | 테너 드럼, 대형 북, 로그 드럼, 귀로, 마라카스, 카바사 | 115 |
| `vsco_effects` | 슬랩스틱, 비브라슬랩, 플렉사톤, 래칫, 모루, 브레이크 드럼, 공 | 33 |

```sh
python3 -m synthdive bgm clocktower --bars 8 -o output/clocktower.wav --score-out output/clocktower.json
python3 -m synthdive sfx vsco_strings -o output/vsco_strings.wav
python3 -m synthdive sfx vsco_winds -o output/vsco_winds.wav
python3 -m synthdive sfx vsco_keys -o output/vsco_keys.wav
python3 -m synthdive sfx vsco_bells -o output/vsco_bells.wav
python3 -m synthdive sfx vsco_rhythm -o output/vsco_rhythm.wav
python3 -m synthdive sfx vsco_effects -o output/vsco_effects.wav
```

### 음높이가 있는 악기

`voice`와 `pitch`를 함께 적고, 원하는 주법을 `articulation`으로 선택합니다. 각 행의 첫 주법이 기본값입니다. 아래 음역은 엔진에서 입력 가능한 범위입니다.

| 악기 | 음역 | 주법 |
| --- | --- | --- |
| 독주 바이올린 `solo_violin` | G3–C7 | `vibrato`, `pizzicato`, `spiccato`, `tremolo` |
| 바이올린 섹션 `violin_section` | G3–D6 | `vibrato`, `pizzicato`, `spiccato`, `tremolo` |
| 비올라 섹션 `viola_section` | C3–D6 | `vibrato`, `pizzicato`, `spiccato`, `tremolo` |
| 첼로 섹션 `cello_section` | C2–F5 | `vibrato`, `pizzicato`, `spiccato`, `tremolo` |
| 독주 콘트라베이스 `solo_contrabass` | E1–B3, 비브라토는 F#1부터 | `sustain`, `vibrato`, `pizzicato`, `spiccato`, `tremolo` |
| 피콜로 `piccolo` | G5–G7, 스타카토는 A#5–A#7 | `sustain`, `staccato` |
| 뮤트 호른 `muted_horn` | A#2–F5 | `mute` |
| 뮤트 트럼펫 `muted_trumpet` | A#3–A5 | `straight`, `harmon` |
| 파이프 오르간 `pipe_organ` | 손건반 C2–C7, 발건반 C2–F#4 | `quiet`, `full`, `pedal_quiet`, `pedal_full` |
| 업라이트 Nr. 1 `upright_piano` | C1–G7 | `hit` |
| 업라이트 Player `player_piano` | A0–C8 | `hit` |
| 실로폰 `xylophone` | G4–C8 | `hit` |
| 튜블러 벨 `tubular_bells` | C5–F6 | `hit` |

- 현악기는 독주와 섹션의 서로 다른 연주를 사용합니다. `sustain`은 콘트라베이스의 논 비브라토, `vibrato`는 비브라토를 넣어 활로 켠 녹음입니다. 각 음색의 음역 안에서 가까운 녹음을 찾아 음정을 맞춥니다.
- 같은 건반을 두 피아노로 비교할 수 있습니다. 두 피아노 모두 `velocity` 54와 95에서 강도별 녹음을 바꿉니다. 피아노 페달이나 별도 키 릴리즈 이벤트는 기존 `piano` 음색에서 지원합니다.
- 오르간은 건반과 음색 조합을 주법으로 선택합니다. `pedal_quiet`과 `pedal_full`은 발로 연주하는 저음 건반입니다. 손건반과 별도 이벤트로 겹쳐 쓸 수 있습니다.

### 음높이를 지정하지 않는 타악기

| 악기 | 주법 |
| --- | --- |
| 핑거 심벌 `finger_cymbals`, 모루 `anvil`, 비브라슬랩 `vibraslap` | `hit` |
| 브레이크 드럼 `brake_drum`, 슬랩스틱 `slapstick` | 각각 `hammer`, `snap` |
| 공 `gong` | `hit`, `scrape` |
| 벨 트리 `bell_tree` | `stroke`, `scrape`, `metal`, `wood` |
| 슬레이 벨 `sleigh_bells` | `hit`, `jingle`, `shake` |
| 아고고 `agogo` | `bell_1`, `bell_2`, `bell_3` |
| 플렉사톤 `flexatone` | `shake`, `fast`, `long`, `slap` |
| 테너 드럼 `tenor_drum`, 로그 드럼 `log_drum` | `low`, `high` |
| 대형 북 `large_drum` | `mallet`, `hand`, `sticks`, `brush`, `rimshot` |
| 귀로 `guiro` | `scrape`, `fast`, `slow`, `hit`, `short`, `long` |
| 래칫 `ratchet` | `crank`, `fast`, `slow` |
| 마라카스 `maracas` | `hit`, `shake` |
| 카바사 `cabasa` | `shake`, `roll` |

### 연주와 출처

`velocity`는 1–127입니다. 같은 음과 강도에 여러 테이크가 있으면 시간순으로 교대합니다. `duration`은 효과음에서 초, BGM에서 4분음표 단위입니다. 지정하면 `release`로 뒤에 남길 최대 울림을 초 단위로 설정할 수 있습니다. 생략하면 내장 녹음 구간을 재생합니다. 피치카토와 타격은 길게 입력해도 한 번만 연주합니다. 활로 켜는 지속음과 트레몰로, 관악기 지속음, 오르간은 긴 음을 유지한 뒤 그 테이크에서 연주자가 음을 끊는 부분을 이어 붙입니다.

```json
{
  "kind": "bgm", "bpm": 114, "length": 4,
  "events": [
    {"voice":"solo_contrabass","pitch":"D2","articulation":"pizzicato","at":0},
    {"voice":"solo_violin","pitch":"A4","articulation":"vibrato","at":0,"duration":1.5},
    {"voice":"viola_section","pitch":"F4","articulation":"spiccato","at":0.5},
    {"voice":"log_drum","articulation":"high","at":1,"velocity":70},
    {"voice":"solo_violin","pitch":"D5","at":1.5,"duration":1.8},
    {"voice":"xylophone","pitch":"F5","at":2,"velocity":65},
    {"voice":"piccolo","pitch":"D6","articulation":"staccato","at":3,"velocity":68}
  ]
}
```

`python3 -m synthdive list`의 `vsco_articulations`와 `articulation_midi_ranges`에 주법과 음역이 표시됩니다. 렌더 보고서의 `vsco_takes`를 [녹음 목록](../synthdive/banks/vsco.json)에서 찾으면 원본 경로, 기준 음, 강도, 보정값과 길이를 확인할 수 있습니다. `offset`과 `release_offset`은 원본을 32 kHz로 변환한 뒤의 위치이며 `gate`는 뱅크 안에서 지속음과 끝소리가 나뉘는 지점입니다.

[음원 출처와 편집 내역](../synthdive/banks/CREDITS.txt)에 기재한 CC0 원본을 폴더 구조 그대로 준비한 뒤, FFmpeg가 설치된 환경에서 `python3 tools/build_vsco.py /path/to/VSCO-2-CE`로 재빌드할 수 있습니다.

## 팀발레스 · 카우벨 · 클라베스 · 글로켄슈필 · 윈드차임

`voice`로 악기를, `articulation`으로 주법을 선택합니다. 각 악기의 첫 주법이 기본값입니다. `python3 -m synthdive list`의 `bright_percussion_articulations`에 42개 주법이 나옵니다.

| 악기 | 실연 구간 | 주법 |
| --- | ---: | --- |
| 팀발레스 `timbales` | 16 | 고음·저음 북 `high`·`low`, 고음 북 림샷 `high_rimshot`, 짧은 타격 `high_short`·`low_short`, 악센트 `accent`, 약한 연타 뒤 강하게 치는 `ruff`, 두 번 치는 `double` |
| 카우벨 `cowbell` | 29 | 기본 타격 `hit`, 오픈·뮤트 `open`·`muted`, 낮은 벨 `low_open`·`low_muted`, 더블 `double`, 드럼스틱 `drumstick`, 플라스틱 번들 스틱 `blastick`, 울림을 막고 여러 지점을 친 `stopped` |
| 클라베스 `claves` | 18 | 기본·밝은 타격 `hit`·`bright`, 저음·고음 `low`·`high`, 긴 옆면을 맞대는 `side`, 튕기는 `bounce` |
| 글로켄슈필 `glockenspiel` | 53 | 일반 단음 `hit`, 플라스틱 말렛 `plastic_mallet`, 상행·하행 글리산도 `glissando_up`·`glissando_down`, 빠른 `fast_glissando_up`·`fast_glissando_down`, 느린 `slow_glissando_up`·`slow_glissando_down`, 5음 음계 `pentatonic_up`·`pentatonic_down` |
| 윈드차임 `wind_chimes` | 9 | 상행·하행 `up`·`down`, 빠른 상행 `fast_up`, 느린 상행·하행 `slow_up`·`slow_down`, 불규칙하게 흔들기 `random`, 긴 잔향의 36바 차임 `long_up`·`long_down`, 알루미늄 풍경 `aluminum` |

**음정과 강약**

- 글로켄슈필 단음에만 `pitch`를 적습니다. `hit`는 G5–C8(MIDI 79–108), `plastic_mallet`은 C6–G7(84–103)입니다. 악보에는 실제 들릴 음을 적으세요. 원본 파일의 옥타브 표기가 서로 달라 각 금속판의 기본 주파수를 측정해 조율했습니다. 플라스틱 말렛은 빈티지 완구 글로켄슈필을 녹음한 것으로, 일반 단음과 악기 자체도 다릅니다.
- 글로켄슈필 `hit`는 `velocity` 58과 96, 카우벨 `hit`는 44·76·104, 클라베스 `hit`·`bright`는 58과 94부터 강한 녹음으로 전환합니다. 같은 주법과 강도에 여러 녹음이 있으면 시간순으로 교대합니다.
- 팀발레스의 `high`·`low`·`high_rimshot`은 연주자가 명시한 주법입니다. 나머지 다섯 주법은 개별 타격에 설명이 없는 50개 타격 중에서 음높이·감쇠·타격 간격을 비교하고 청취해 분류했습니다. 러프와 더블은 한 번에 녹음된 연주를 그대로 씁니다.

**스윕과 잔향**

`duration`을 생략하면 녹음의 속도와 잔향을 유지합니다. 글로켄슈필 글리산도와 윈드차임 방향별 스윕에 길이를 지정하면 음높이를 유지하며 쓸어 연주한 구간만 늘이거나 줄입니다. 마지막 타격 이후로는 같은 녹음에서 잦아드는 부분을 이어 붙입니다. 일반 타격과 `random`·`aluminum`은 녹음 속도 그대로 지정한 길이까지 재생한 뒤 감쇠합니다.

`duration`은 효과음에서 초, BGM에서 4분음표 단위입니다. `release`는 그 뒤에 남길 최대 울림으로 0–12초입니다. 기본값은 팀발레스 1.1초, 카우벨 0.85초, 클라베스 0.35초, 글로켄슈필 3.5초, 윈드차임 10초입니다. 36바 차임의 긴 잔향을 전부 들으려면 효과음 `length`를 34초 이상으로 잡고 `duration`과 `release`를 생략하세요.

```json
{
  "kind": "bgm", "bpm": 108, "length": 4,
  "events": [
    {"voice":"timbales","articulation":"low","at":0},
    {"voice":"claves","articulation":"side","at":0},
    {"voice":"glockenspiel","pitch":"E6","at":0.25,"velocity":75},
    {"voice":"cowbell","articulation":"low_muted","at":0.5},
    {"voice":"claves","at":1.5},
    {"voice":"glockenspiel","articulation":"plastic_mallet","pitch":"G6","at":2},
    {"voice":"wind_chimes","articulation":"fast_up","at":2.5,"duration":1.5,"release":1.1,"gain":0.35},
    {"voice":"claves","at":3},
    {"voice":"timbales","articulation":"ruff","at":3.25}
  ]
}
```

```sh
python3 -m synthdive sfx timbales -o output/timbales.wav
python3 -m synthdive sfx cowbell -o output/cowbell.wav
python3 -m synthdive sfx claves -o output/claves.wav
python3 -m synthdive sfx glockenspiel -o output/glockenspiel.wav
python3 -m synthdive sfx wind_chimes -o output/wind_chimes.wav
python3 -m synthdive bgm lanterns --bars 4 -o output/lanterns.wav --score-out output/lanterns.json
```

**녹음 출처**

다섯 악기의 실연 구간 125개는 모두 [CC0](https://creativecommons.org/publicdomain/zero/1.0/)입니다. [VCSL](https://versilian-studios.com/vcsl/)과 [VSCO 2 CE](https://github.com/sgossner/VSCO-2-CE)의 WAV 66개, Freesound 녹음 34개에서 추출한 59개 구간을 사용했습니다. 렌더 보고서의 `percussion_takes` 키로 [녹음 목록](../synthdive/banks/bright_percussion.json)에서 원본과 편집 위치를 확인할 수 있습니다. `offset`은 원본에서 시작한 위치, `frames`는 추출 길이, `sweep_end`는 추출 구간 안에서 잔향으로 넘어가는 위치입니다. 단위는 32 kHz 프레임입니다.

재빌드하려면 [출처](../synthdive/banks/CREDITS.txt)의 WAV와 Freesound HQ 미리듣기 파일(`<ID>.mp3`)을 모아 FFmpeg가 설치된 환경에서 `python3 tools/build_bright_percussion.py /path/to/takes`를 실행하세요.

## 콩가 · 봉고 · 카혼

`pitch` 없이 `voice`와 `articulation`으로 연주합니다. 아래에서 각 행의 첫 주법이 기본값입니다. `python3 -m synthdive list`의 `hand_drum_articulations`에서 전체 목록을 볼 수 있습니다.

| 악기 | 녹음 구간 | 주법 |
| --- | ---: | --- |
| 콩가 `conga` | 51 | 오픈·뮤트·탭·슬랩 `open`·`muted`·`tap`·`slap`, 높은 퀸토 `quinto_open`·`quinto_muted`·`quinto_tap`·`quinto_slap`, 낮은 툼바 `tumba_open`·`tumba_muted`·`tumba_tap`, 저음 북을 바닥에 놓거나 들어 올린 타격과 슬랩 `low_open`·`low_lifted`·`low_slap`, 퀸토의 손바닥 아래쪽 타격·손끝 타격·플램 `heel`·`tip`·`flam` |
| 봉고 `bongo` | 38 | 고음·저음 북의 오픈 `high_open`·`low_open`, 뮤트 `high_muted`·`low_muted`, 지속 롤 `high_roll`·`low_roll`, 슬랩 `open_slap`·`closed_slap`, 엄지와 손끝을 교대하는 마노테오 `manoteo`, 네 손가락 롤 `high_finger_roll`·`low_finger_roll` |
| 카혼 `cajon` | 24 | 저음·짧은 저음·밝은 톤 `bass`·`short_bass`·`tone`, 둔탁한 타격 두 종류 `thump`·`thud`, 스네어·림샷 `snare`·`rimshot`, 스네어와 저음을 각각 강조한 `slap`·`kick` |

**강약과 반복**

같은 주법과 강도에 녹음이 여러 개면 차례로 교대합니다. `velocity` 1–127 중 아래 값부터 다음 강도의 녹음을 선택합니다.

- 콩가·퀸토의 오픈은 58·94, 뮤트는 80입니다. 툼바의 오픈은 43·73·103, 뮤트는 58·94입니다.
- 봉고 양쪽 북의 오픈·뮤트와 카혼의 `bass`·`short_bass`·`tone`은 58·94입니다. 봉고의 지속 롤은 88입니다.

**연주 길이**

`duration`을 생략하면 원래 녹음의 타이밍을 유지합니다. 지정하면 효과음은 초, BGM은 4분음표 단위입니다. `release`는 `duration` 이후 남길 울림의 최대 길이(초)로 기본값은 콩가 0.75, 봉고 0.6, 카혼 0.5입니다.

- 봉고의 지속 롤은 지정한 길이에 맞춰 연타를 이어 가고 원래 연주에서 잦아드는 끝소리를 연결합니다.
- 마노테오와 네 손가락 롤은 녹음 속 두 타격 또는 네 타격의 간격을 균등하게 조절합니다. 각 타격의 음높이와 상대적인 강약은 유지합니다. 한 타격에 최소 20 ms가 필요합니다. 아래 예시의 마지막 박에서는 손가락 네 개가 16분음표 간격으로 들어갑니다.

```json
{
  "kind": "bgm", "bpm": 104, "length": 4,
  "events": [
    {"voice":"cajon","articulation":"bass","at":0,"velocity":100},
    {"voice":"conga","articulation":"muted","at":0.5,"velocity":72},
    {"voice":"cajon","articulation":"snare","at":1},
    {"voice":"conga","articulation":"open","at":1.5,"velocity":98},
    {"voice":"bongo","articulation":"manoteo","at":2,"duration":0.75},
    {"voice":"conga","articulation":"tumba_open","at":2.75},
    {"voice":"bongo","articulation":"high_finger_roll","at":3,"duration":1}
  ]
}
```

```sh
python3 -m synthdive sfx conga -o output/conga.wav
python3 -m synthdive sfx bongo -o output/bongo.wav
python3 -m synthdive sfx cajon -o output/cajon.wav
python3 -m synthdive sfx quinto_techniques -o output/quinto_techniques.wav
python3 -m synthdive bgm plaza --bars 4 -o output/plaza.wav --score-out output/plaza.json
```

**출처와 저작자 표시**

[녹음 목록](../synthdive/banks/hand_drums.json)의 113개 구간 중 108개는 CC0입니다. [VCSL](https://versilian-studios.com/vcsl/)과 [VSCO 2 CE](https://github.com/sgossner/VSCO-2-CE)의 WAV 86개, Freesound의 [Sassaby](https://freesound.org/people/Sassaby/packs/28352/), [KJose](https://freesound.org/people/KJose/packs/33631/), [segaface](https://freesound.org/people/segaface/packs/12574/), [bikesnbassboi](https://freesound.org/people/bikesnbassboi/sounds/517522/) 녹음에서 잘라낸 22개 구간입니다. VCSL 카혼의 hit1·2·3은 타격 위치가 명시되지 않아 음색과 감쇠에 따라 각각 `tone`·`short_bass`·`bass`로 분류했습니다. KJose의 봉고 슬랩도 한 파일 안에서 개별 타격의 울림을 듣고 길이를 비교해 오픈과 클로즈를 구분했습니다.

콩가 `heel`·`tip`·`flam`의 5개 녹음은 [ramjac의 Natal Quinto](https://freesound.org/people/ramjac/packs/1302/)로 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)입니다. 이 녹음을 쓴 결과물을 배포할 때는 렌더 보고서의 `percussion_attributions`에 나오는 출처와 변경 내역을 크레딧에 넣으세요. 데모 중 `quinto_techniques`에만 이 녹음을 사용합니다.

`percussion_takes`의 키로 녹음 목록에서 원본을 찾을 수 있습니다. `offset`은 원본에서 시작한 위치, `frames`는 추출한 길이, `onsets`는 타격별 시작점, `end`는 롤에서 끝소리로 넘어가는 지점입니다. 단위는 32 kHz 프레임입니다. 재빌드하려면 [출처](../synthdive/banks/CREDITS.txt)의 WAV와 Freesound HQ 미리듣기 파일(`<ID>.mp3`)을 모은 뒤 FFmpeg가 설치된 환경에서 `python3 tools/build_hand_drums.py /path/to/takes`를 실행하세요.

## 탬버린 · 트라이앵글 · 셰이커

세 악기는 `pitch` 없이 연주합니다. `voice`로 악기를 고르고 `articulation`으로 주법을 지정하세요. `python3 -m synthdive list`의 `hand_percussion_articulations`에서 악기별 주법을 확인할 수 있습니다.

| 악기와 기본 주법 | 실연 녹음 | 주법 |
| --- | ---: | --- |
| `tambourine` · `hit` | 18 | 타격 `hit`, 흔들기 `shake`, 내림·올림 `down`·`up`, 일반·느린·빠른 롤 `roll`·`slow_roll`·`fast_roll`, 크레셴도 `crescendo` |
| `orchestral_triangle` · `open` | 13 | 열린 타격 `open`, 짧은 울림 `damped`, 뮤트 `muted`, 롤 `roll` |
| `shaker` · `shake` | 25 | 내림·올림 `down`·`up`, 더블 `double_down`·`double_up`, 대형 셰이커 `large_down`·`large_up`, 타격 `hit`, 슬랩 `slap`, 롤 `roll`, 에그 셰이커 크레셴도 `crescendo` |

- 셰이커의 기본 `shake`는 연주 순서대로 내림과 올림을 교대합니다. 방향별로 녹음 두 개를 번갈아 쓰며 `velocity` 80부터 밝은 HighFaster 음색을 선택합니다. `double_down`과 `double_up`은 원본 Double 그룹의 각 방향을 한 번씩 재생합니다. 두 방향이 모두 필요하면 두 이벤트를 적습니다.
- 트라이앵글의 세 타격은 원본 Hit, HitM, HitFM을 울림 길이에 따라 구분했습니다. `damped`나 `muted`를 연주하면 앞서 울리던 `open`과 `roll`이 멈춥니다. 다음 반복의 첫 타격에도 적용합니다. `voice`가 `triangle`이면 주법을 생략할 때 기존 삼각파를, 주법을 지정할 때 트라이앵글 실연을 사용합니다.
- 탬버린 일반 타격과 트라이앵글 타격은 `velocity` 84부터 강한 녹음을 씁니다. 탬버린 일반 롤은 1–57, 58–97, 98–127 세 강도로 나뉩니다.
- `duration`을 생략하면 녹음 길이대로 연주합니다. 지정하면 롤은 그 시점에 멈추고 녹음한 끝소리가 이어집니다. `crescendo`는 녹음에서 소리가 커지는 구간의 정점을 그 시점에 맞추고 이후 잦아드는 연주를 이어 갑니다. 길이 단위는 효과음에서 초, BGM에서 4분음표입니다. `release`는 `duration` 뒤에 남길 최대 시간(0–12초)입니다.

아래 한 마디에서 셰이커는 강약과 관계없이 방향을 바꾸고, 트라이앵글은 3박째에 울림이 끊깁니다.

```json
{
  "kind": "bgm", "bpm": 112, "length": 4,
  "events": [
    {"voice":"orchestral_triangle","articulation":"open","at":0},
    {"voice":"shaker","at":0,"velocity":94},
    {"voice":"shaker","at":0.5,"velocity":65},
    {"voice":"tambourine","articulation":"hit","at":1},
    {"voice":"shaker","at":1,"velocity":88},
    {"voice":"shaker","at":1.5,"velocity":68},
    {"voice":"orchestral_triangle","articulation":"muted","at":2},
    {"voice":"tambourine","articulation":"fast_roll","at":3,"duration":1,"release":0.3}
  ]
}
```

```sh
python3 -m synthdive sfx tambourine -o output/tambourine.wav
python3 -m synthdive sfx orchestral_triangle -o output/orchestral_triangle.wav
python3 -m synthdive sfx shaker -o output/shaker.wav
python3 -m synthdive bgm boardwalk --bars 4 -o output/boardwalk.wav --score-out output/boardwalk.json
```

[VSCO 2 CE](https://github.com/sgossner/VSCO-2-CE)와 [VCSL](https://versilian-studios.com/vcsl/)의 WAV 50개, brunoboselli의 [탬버린](https://freesound.org/people/brunoboselli/sounds/699895/)과 [에그 셰이커](https://freesound.org/people/brunoboselli/sounds/249706/)에서 추출한 6개 연주 구간은 모두 CC0입니다. 렌더 결과의 `percussion_takes`에서 사용한 키를 [녹음 목록](../synthdive/banks/hand_percussion.json)에서 찾을 수 있습니다. `offset`은 원본 내 시작 위치이며 `frames`, `end`, `peak`는 추출한 구간의 길이, 롤 종료 위치, 크레셴도 정점입니다. 단위는 32 kHz 프레임입니다.

재빌드하려면 [출처](../synthdive/banks/CREDITS.txt)에 안내된 원본 WAV와 Freesound HQ 미리듣기 `699895.mp3`, `249706.mp3`를 모은 뒤 FFmpeg가 설치된 환경에서 `python3 tools/build_hand_percussion.py /path/to/takes`를 실행하세요.

## 팀파니 · 콘서트 베이스 드럼 · 오케스트라 심벌

팀파니는 `pitch`에 D2–A3의 음을 적습니다. 콘서트 베이스 드럼과 오케스트라 심벌은 음높이 없이 `voice`와 `articulation`으로 지정합니다. 아래에서 각 악기의 첫 주법이 기본값입니다.

| 악기 | 주법과 녹음 수 |
| --- | --- |
| `timpani` | 일반 타격 `hit` 18, 댐핑 `damped` 4, 롤 `roll` 10, 점점 세지는 롤 `crescendo` 1, 짧은 상행 `glissando` 2 |
| `concert_bass_drum` | 일반 타격 `hit` 8, 뮤트 `muted` 6, 측면 타격 `side_hit` 1, 롤 `roll` 4, 빠른 롤 `fast_roll` 4, 크레셴도 `crescendo` 2, 문지르기 `rub` 2 |
| `orchestral_cymbal` | 맞부딪치기 `clash` 8, 짧은 맞부딪치기 `short_clash` 2, 매달린 심벌 타격 `suspended` 4, 스틱 `stick` 3, 벨 `bell` 3, 롤 `roll` 3, 크레셴도 `crescendo` 5, 활 `bowed` 2, 긁기 `scrape` 2 |

- `velocity`로 강약을 조절합니다. 같은 음과 세기에 여러 녹음이 있으면 순서대로 교대합니다. 팀파니 롤은 드럼 다섯 대에서 각각 두 가지 강도로 녹음했으며 84부터 강한 롤을 씁니다. 팀파니는 가까운 녹음을 선택해 요청 음으로 이조합니다.
- `duration`을 생략하면 원래 길이로 재생합니다. 지정하면 효과음은 초, BGM은 4분음표 단위입니다. `release`는 `duration` 뒤에 남길 울림의 최대 시간으로 0~12초입니다. 명시한 주법의 기본값은 팀파니 2.2초, 큰북 7초, 심벌 10초입니다. 효과음은 파일 끝까지, BGM은 다음 반복에 걸쳐 울립니다.
- `roll`과 `fast_roll`은 지정한 시점에 연타를 멈춥니다. 팀파니는 같은 연주의 끝소리, 큰북과 심벌은 연주 강도에 맞춘 별도 릴리즈 녹음을 연결합니다. 긴 롤은 녹음 내부를 겹쳐 반복합니다.
- `crescendo`의 `duration`은 강조할 박까지의 길이입니다. 길이가 가까운 녹음을 골라 정점 앞쪽을 잘라 부드럽게 시작하거나 음높이를 유지하며 늘립니다. 정점 이후의 연주와 잔향은 그대로 이어집니다. 아래 예에서는 큰북과 심벌이 4박째 끝에서 함께 커지고 다음 마디 첫 박에 팀파니가 들어옵니다.
- 팀파니 `glissando`는 녹음에서 실제로 음이 올라가는 두 구간을 씁니다. 원작자는 손 댐핑, 말렛 압력과 미끄러뜨리기 등이 포함됐다고 설명하며 각 구간의 동작은 따로 표기하지 않았습니다. 페달 조작은 확인되지 않았습니다. `pitch`는 시작음이며 변화 폭은 녹음에 고정됩니다.

```json
{
  "kind": "bgm", "bpm": 116, "length": 8,
  "events": [
    {"voice":"concert_bass_drum","articulation":"crescendo","at":0,"duration":4,"release":2.2},
    {"voice":"orchestral_cymbal","articulation":"crescendo","at":2,"duration":2,"release":3.2},
    {"voice":"timpani","articulation":"hit","pitch":"D2","at":4,"velocity":110},
    {"voice":"timpani","articulation":"damped","pitch":"A2","at":5.5},
    {"voice":"timpani","articulation":"roll","pitch":"D3","at":6,"duration":1.5,"release":0.75}
  ]
}
```

```sh
python3 -m synthdive sfx timpani_techniques -o output/timpani_techniques.wav
python3 -m synthdive sfx concert_bass_drum -o output/concert_bass_drum.wav
python3 -m synthdive sfx orchestral_cymbal -o output/orchestral_cymbal.wav
python3 -m synthdive bgm bastion --bars 4 -o output/bastion.wav --score-out output/bastion.json
```

[VSCO 2 CE 팀파니](https://github.com/sgossner/VSCO-2-CE/tree/440300901dfe9275fd84e0b7763af1f8443ae62e/Percussion/Timpani), [VCSL 큰북과 심벌](https://github.com/sgossner/VCSL/tree/7f9e4b50cf48d03092cbcb8091c77bc67cd81409), [spt3125의 팀파니 변형 타격](https://freesound.org/people/spt3125/sounds/24809/), [hallkev의 팀파니 롤](https://freesound.org/people/hallkev/sounds/428611/)은 모두 CC0입니다. 일반 팀파니 타격 18개는 기존 뱅크를 재사용합니다. 새로 넣은 연주 구간은 76개, 전용 릴리즈는 11개입니다.

렌더 결과의 `percussion_takes`에서 사용한 테이크를 확인할 수 있습니다. [녹음 목록](../synthdive/banks/orchestral_percussion.json)의 `offset`, `frames`, `end`, `peak` 단위는 32 kHz 프레임이며, `dynamic`은 해당 강도의 최소 벨로시티입니다. 이름 끝의 `_rel`은 같은 이름의 연주에 연결한 `release_file`입니다. [출처](../synthdive/banks/CREDITS.txt)의 WAV 파일 및 Freesound HQ 미리듣기 `24809.mp3`, `428611.mp3`를 모아 FFmpeg가 설치된 환경에서 `python3 tools/build_orchestral_percussion.py /path/to/takes`를 실행하면 뱅크를 재빌드할 수 있습니다.

## 마림바 싱글 스트로크 · 더블 스트로크 · 롤 · 데드 스트로크

`voice`를 `marimba`로 지정하고 `pitch`에 F2–C7의 음을 입력합니다. 주법을 생략하면 기존 VCSL 단음을 사용합니다. `raindrops`는 네 주법을 섞은 108 BPM 마림바 독주 루프입니다.

| `articulation` | 음원 | `velocity`에 따라 선택하는 강약 |
|---|---|---|
| `single_stroke` | 양모 말렛 단음 30개 | 1–57 pp, 58–97 mf, 98–127 ff |
| `double_stroke` | 실제 롤의 마지막 두 타격 25구간 | 1–97 mf, 98–127 ff |
| `roll` | 말렛으로 연타한 롤 30개 | 1–57 pp, 58–97 mf, 98–127 ff |
| `dead_stroke` | 말렛으로 음판의 울림을 막은 타격 25개 | 1–75 pp, 76–127 ff |

- 한 강약 안에서 가장 가까운 녹음을 고르고 측정된 주파수에 맞춰 이조합니다. 원본 85개에 더블 스트로크용 구간 25개를 표시했습니다. 같은 손으로 두 번 친 전용 녹음인지는 확인되지 않았습니다.
- 더블 스트로크는 두 음 사이의 울림과 마지막 타격의 감쇠까지 이어서 재생합니다. 기본 간격은 원본의 84~142 ms를 이조 비율에 따라 조정한 값입니다. 원하는 간격이 있으면 `gap_ms`를 60~180으로 지정합니다.
- `duration`을 생략하면 해당 녹음을 끝까지 재생합니다. 지정하면 그 길이 뒤에 `release`(기본 0.48초)가 시작됩니다. 더블 스트로크의 둘째 타격까지 들으려면 충분한 길이를 확보하세요. 롤은 긴 음에 중간 연타 구간을 겹쳐 이어 붙이고 끝에는 실제 음판의 감쇠음을 붙입니다.

```json
{
  "kind": "sfx", "length": 5, "room": 0.12,
  "events": [
    {"voice":"marimba","articulation":"single_stroke","at":0.05,"pitch":"C4","velocity":85},
    {"voice":"marimba","articulation":"dead_stroke","at":0.9,"pitch":"C4","velocity":85},
    {"voice":"marimba","articulation":"double_stroke","at":1.6,"pitch":"G4","gap_ms":115},
    {"voice":"marimba","articulation":"roll","at":2.35,"pitch":"C5","duration":1.7,"release":0.6}
  ]
}
```

```sh
python3 -m synthdive sfx marimba_single_stroke -o output/marimba_single_stroke.wav
python3 -m synthdive sfx marimba_double_stroke -o output/marimba_double_stroke.wav
python3 -m synthdive sfx marimba_roll -o output/marimba_roll.wav
python3 -m synthdive sfx marimba_dead_stroke -o output/marimba_dead_stroke.wav
python3 -m synthdive bgm raindrops --bars 4 -o output/raindrops.wav --score-out output/raindrops.json
```

[아이오와 대학교의 마림바 녹음](https://theremin.music.uiowa.edu/Mismarimba.html)은 Andrew Thierauf가 연주했습니다. [대학의 사용 안내](https://theremin.music.uiowa.edu/MIS.html)에 따라 프로젝트에 사용할 수 있습니다. [출처](../synthdive/banks/CREDITS.txt)와 [녹음별 음높이 및 위치](../synthdive/banks/marimba_techniques.json)는 뱅크에 포함됩니다. 렌더 결과의 `marimba_takes`로 사용한 항목을 찾고 `marimba_adaptations`에서 롤을 활용한 더블 스트로크를 확인할 수 있습니다.

재빌드할 때는 위 목록의 pp·mf 옥타브 AIFF와 [개별 ff 스테레오 AIFF](https://theremin.music.uiowa.edu/MIS-Pitches-2012/MISmarimba2012.html)를 같은 폴더에 모은 뒤 FFmpeg가 설치된 환경에서 `python3 tools/build_marimba.py /path/to/takes`를 실행하세요.

## 하프 글리산도 · 아르페지오 · 하모닉스 · 뮤트

`voice`를 `harp`로 지정합니다. 주법을 생략하면 기존 콘서트 하프 단음을 연주합니다. `waterlily`는 네 주법을 섞은 하프 독주 루프입니다.

| `articulation` | 녹음 | 연주 방법 |
|---|---|---|
| `glissando` | 상행 3개, 하행 3개, 왕복 2개 | `direction`은 `up`(기본), `down`, `up_down`입니다. 방향별로 연주 순서에 따라 테이크를 교대합니다. |
| `arpeggio` | 조율한 소형 장난감 하프에서 한 번에 펼친 화음 1개 | `pitches`를 생략하면 녹음된 화음을 그대로 재생합니다. |
| `arpeggio`와 `pitches` | VCSL 콘서트 하프 단음 | A1–C#7에서 2~8음을 골라 `up` 또는 `down` 방향으로 펼칩니다. 첫 음부터 마지막 음까지 걸리는 `spread`는 `duration`보다 짧게 설정합니다. |
| `harmonic` | C5 플라절렛 실연 2개 | `pitch`는 들리는 음높이(C4–C6)입니다. `velocity` 1~82와 83~127에 서로 다른 녹음을 사용합니다. `duration`과 선택 사항인 `release`로 잔향을 조절합니다. |
| `mute` | 현의 울림을 손으로 막는 에투페 실연 8개 | `pitch`는 G2–F4입니다. C3부터 C4까지 녹음한 다장조 음계에서 가까운 현을 고릅니다. 마지막 C4는 울림을 더 길게 둔 뒤 막습니다. |

- 하모닉스와 뮤트는 원음의 주파수를 측정해 요청한 음으로 이조합니다. 기존 음 전체를 끊는 기능은 없습니다.
- 글리산도와 녹음된 아르페지오는 `speed`를 0.6~1.6으로 조절해 원래 음높이로 재생합니다. 두 주법과 뮤트는 `duration`을 생략하면 녹음 끝까지 재생합니다. 지정한 길이가 더 짧으면 끝을 페이드 처리합니다.
- 직접 펼치는 화음은 `duration`이 필수이며 모든 현이 같은 시점에 릴리즈를 시작합니다. `spread` 기본값은 0.3과 `duration`의 60% 중 작은 값입니다. `at`, `duration`, `spread`의 단위는 효과음에서 초, BGM에서 4분음표입니다. `release`는 항상 초입니다.

```json
{
  "kind": "sfx", "length": 7, "room": 0.15,
  "events": [
    {"voice":"harp","articulation":"glissando","direction":"up","at":0.05},
    {"voice":"harp","articulation":"arpeggio","at":1.4,"pitches":["C3","G3","E4","D5"],"spread":0.48,"duration":1.7},
    {"voice":"harp","articulation":"harmonic","at":2.4,"pitch":"C5","duration":1.2,"velocity":86},
    {"voice":"harp","articulation":"mute","at":3.9,"pitch":"D3"},
    {"voice":"harp","articulation":"arpeggio","at":4.6,"duration":2.2}
  ]
}
```

```sh
python3 -m synthdive sfx harp_glissando -o output/harp_glissando.wav
python3 -m synthdive sfx harp_arpeggio -o output/harp_arpeggio.wav
python3 -m synthdive sfx harp_harmonic -o output/harp_harmonic.wav
python3 -m synthdive sfx harp_mute -o output/harp_mute.wav
python3 -m synthdive bgm waterlily --bars 4 -o output/waterlily.wav --score-out output/waterlily.json
```

Daniel Musiklexikon이 퍼블릭 도메인으로 공개한 [하모닉스](https://commons.wikimedia.org/wiki/File:String_harmonic_overtones_on_a_harp.oga), [에투페](https://commons.wikimedia.org/wiki/File:Etouffer.ogg), [다장조 글리산도](https://commons.wikimedia.org/wiki/File:Gliss.ogg), [화음 글리산도](https://commons.wikimedia.org/wiki/File:AkkordGliss.ogg)를 사용했습니다. [everythingsounds](https://freesound.org/people/everythingsounds/sounds/594961/)와 [designerschoice](https://freesound.org/people/designerschoice/sounds/809123/)의 글리산도, [dobroide의 소형 하프 아르페지오](https://freesound.org/people/dobroide/sounds/4501/)는 CC BY 4.0입니다. 해당 녹음을 사용한 WAV를 배포할 때 [크레딧](../synthdive/banks/CREDITS.txt)을 포함하세요.

렌더 결과의 `harp_takes`를 [녹음 구간과 주파수 목록](../synthdive/banks/harp_techniques.json)과 대조할 수 있습니다. `harp/키_레이어`는 기존 단음 뱅크의 항목입니다. 직접 지정한 화음은 `harp_adaptations`에도 표시합니다. 뱅크를 다시 만들려면 위 Commons 원본 4개와 Freesound HQ 미리듣기 `594961.mp3`, `809123.mp3`, `4501.mp3`를 한 폴더에 모은 뒤 FFmpeg가 설치된 환경에서 `python3 tools/build_harp.py /path/to/takes`를 실행하세요.

## 피아노 페달 · 릴리즈 · 글리산도

`voice`가 `piano`인 이벤트에 아래 주법을 지정합니다. `piano_study`는 네 주법을 함께 들을 수 있는 84 BPM 피아노 루프입니다.

| articulation | 실연 녹음 | 악보에서의 역할 |
|---|---|---|
| `sustain_pedal` | 스타인웨이 B 페달 지속음 60개 | `at`에 페달을 밟고 `duration` 후에 뗍니다. 같은 피아노의 화음 전체에 한 번만 지정합니다. |
| `key_release` | 야마하 C5 건반별 해머 복귀음 83개 | `pitch`로 건반을 지정해 손을 떼는 소리만 냅니다. A0~G7을 반음마다 녹음했습니다. |
| `pedal_noise` | 나이트 업라이트의 페달 작동음 8개 | `action`을 `down` 또는 `up`으로 지정합니다. 방향별 네 테이크를 교대하며 페달 상태는 바꾸지 않습니다. |
| `glissando` | 흑건 상행과 에식스 피아노 스윕 등 4개 | `direction`은 `up`(기본) 또는 `down`입니다. 방향마다 두 테이크를 교대합니다. `speed`는 0.6~1.6이며 기본값은 1입니다. |

음표의 `duration`은 손가락이 건반을 누르고 있는 시간입니다. 음표 도중 페달을 밟으면 이미 울리던 음도 이어지고, 손을 뗀 뒤 밟으면 끝난 음을 되살리지 않습니다. 페달을 먼저 떼면 손가락이 누르고 있는 음은 계속 울립니다. 건반과 페달을 모두 놓은 뒤 `release` 시간에 걸쳐 감쇠하고 기존 스타인웨이 댐퍼 릴리즈 녹음 48개를 음역과 강도에 맞게 사용합니다. 페달 지속음은 원음 기준 저음 20초, 중음 15초, 고음 9초 이내에서 자연 감쇠하며 반복하지 않습니다.

- 일반 음표의 `key_release`로 해머 복귀음의 상대 음량을 조절합니다. 0~4이며 페달과 겹치면 기본 0.55, 그 외에는 기존 악보와 동일하게 기본 0입니다. `sustain_pedal` 이벤트의 `pedal_noise`는 0~4이며 기본 1입니다. 0으로 설정해도 페달의 지속 효과는 유지합니다.
- 독립된 피아노마다 음표와 페달에 같은 `line` 이름을 지정합니다. 생략한 이벤트끼리는 기본 피아노를 공유합니다. 같은 피아노의 페달 구간은 겹칠 수 없습니다. BGM 루프 경계를 넘는 구간도 적용됩니다.
- 페달 구간에는 `duration`이 필요합니다. 나머지 세 주법에서는 생략하면 녹음 끝까지, 지정하면 해당 길이까지만 재생합니다. SFX는 프로젝트 끝에서 멈춥니다. 글리산도는 연주 전체를 녹음한 고정 음역의 효과음입니다. 시작음과 끝음은 지정하지 않으며 속도 변경 시 음높이를 유지합니다.

```json
{
  "kind":"sfx", "length":4, "room":0.1,
  "events":[
    {"voice":"piano","articulation":"sustain_pedal","at":0,"duration":2.4,"pedal_noise":0.8},
    {"voice":"piano","at":0.1,"pitch":"D3","duration":0.3,"velocity":73,"key_release":0.6},
    {"voice":"piano","at":0.4,"pitch":"A3","duration":0.35,"velocity":70},
    {"voice":"piano","at":0.7,"pitch":"F4","duration":0.4,"velocity":78}
  ]
}
```

```sh
python3 -m synthdive sfx piano_sustain_pedal -o output/piano_sustain_pedal.wav
python3 -m synthdive sfx piano_key_release -o output/piano_key_release.wav
python3 -m synthdive sfx piano_pedal_noise -o output/piano_pedal_noise.wav
python3 -m synthdive sfx piano_glissando -o output/piano_glissando.wav
python3 -m synthdive bgm piano_study --bars 4 -o output/piano_study.wav --score-out output/piano_study.json
```

페달 비교 시연은 같은 타건을 페달 없이 한 번, 페달을 밟고 한 번 연주합니다. 키 릴리즈와 페달 노이즈 단독 시연에서는 작은 소리를 듣기 쉽게 WAV 전체가 정규화됩니다.

[Versilian VCSL](https://github.com/sgossner/VCSL), [gracebirkita의 흑건 상행](https://freesound.org/people/gracebirkita/sounds/146271/), [Thskk의 에식스 피아노 스윕](https://freesound.org/people/Thskk/sounds/396964/)은 CC0입니다. 에식스 녹음의 방향은 청음과 주파수 분석으로 분류했습니다. 건반 복귀음은 Alexander Holm의 [Salamander Grand Piano v3](https://sfzinstruments.github.io/pianos/salamander/)(CC BY 3.0)입니다. 해당 녹음을 쓴 WAV를 배포할 때는 [크레딧](../synthdive/banks/CREDITS.txt)을 포함하세요. 렌더 결과의 `piano_takes`를 [파일별 목록](../synthdive/banks/piano_techniques.json)과 대조할 수 있습니다.

재빌드하려면 목록의 VCSL Sus와 Pedal WAV, Salamander의 `rel1.flac`~`rel83.flac`, Freesound HQ 미리듣기 `146271.mp3`와 `396964.mp3`를 한 폴더에 모은 후 FFmpeg가 설치된 환경에서 `python3 tools/build_piano.py /path/to/takes`를 실행합니다. 기존 `piano.npz`는 그대로 사용합니다.

## 관악기 주법

금관 4종과 목관 4종에 `articulation`을 지정합니다. 음역은 기존 악기와 같고 음명은 실음입니다. 주법을 생략하면 기존 지속음을 재생합니다.

| articulation | 녹음 구간 | 연주 방식 |
|---|---:|---|
| `legato` | 57 | 같은 악기·같은 `line`의 레가토 음표가 맞닿거나 겹치면 다음 어택을 건너뜁니다. 녹음에서 음이 바뀌는 순간을 다음 음표에 맞춥니다. |
| `staccato` | 303 | 악기별 짧은 발음으로 한 번만 연주합니다. 강약이 있는 음은 velocity 78부터 강음을 사용하고, 같은 음을 반복하면 녹음을 교대합니다. |
| `vibrato` | 90 | 비브라토 단음을 연주합니다. 기존 오보에 Vib 뱅크의 18개를 포함합니다. |
| `flutter_tonguing` | 44 | 플러터 텅잉 녹음을 이조해 섞고, 녹음에서 측정한 혀 떨림으로 해당 악기의 지속음 세기를 조절합니다. |

레가토는 기본적으로 반음·온음 상행과 하행을 연결합니다. 클라리넷의 단3도, 호른의 장3도 상행처럼 추가 녹음이 있는 음정도 사용합니다. 해당 음정이 없으면 지속음끼리만 교차합니다. 루프 경계에서도 연결되며 쉼표 뒤에는 새로 발음합니다. 같은 악기에서 여러 성부가 겹치면 성부마다 `line`에 다른 이름을 지정하세요.

| voice | 레가토 전환의 원악기 | 비브라토 원악기 | 플러터 텅잉 원악기 |
|---|---|---|---|
| flute | 플루트 | 플루트 | 중국 대나무 플루트 |
| oboe | 클라리넷 | 오보에 | 중국 대나무 플루트 |
| clarinet | 클라리넷 | 클라리넷 | 베이스 클라리넷 |
| bassoon | 클라리넷 | 바순 | 베이스 클라리넷 |
| horn | 호른 장3도 상행, 그 외 트럼펫 | 트롬본 | 호른 |
| trumpet | 트럼펫 | 트럼펫 | 트럼펫 |
| trombone | 트럼펫 | 트롬본 | 트럼펫 |
| tuba | 트럼펫 | 튜바 | 튜바 |

렌더 결과의 `wind_takes`는 [원본 목록](../synthdive/banks/wind_techniques.json)에 있는 녹음 키입니다. 다른 악기 녹음을 섞은 항목은 `wind_adaptations`에 표시합니다. 레가토용 오보에 지속음 18개는 표의 네 주법 녹음 수와 별도입니다. 주법 녹음의 실제 음역을 벗어나면 가까운 녹음을 이조하므로 원음과 음색이 달라질 수 있습니다.

```json
{
  "kind":"sfx", "length":3.5, "room":0.1,
  "events":[
    {"voice":"flute","articulation":"legato","at":0,"pitch":"E5","duration":0.5},
    {"voice":"flute","articulation":"legato","at":0.5,"pitch":"F5","duration":0.7},
    {"voice":"trumpet","articulation":"staccato","at":1.3,"pitch":"D4","duration":0.2},
    {"voice":"oboe","articulation":"vibrato","at":1.6,"pitch":"A4","duration":1.3},
    {"voice":"horn","articulation":"flutter_tonguing","at":1.6,"pitch":"F4","duration":1.3}
  ]
}
```

```sh
python3 -m synthdive sfx wind_legato -o output/wind_legato.wav
python3 -m synthdive sfx wind_staccato -o output/wind_staccato.wav
python3 -m synthdive sfx wind_vibrato -o output/wind_vibrato.wav
python3 -m synthdive sfx wind_flutter_tonguing -o output/wind_flutter_tonguing.wav
python3 -m synthdive bgm windswept --bars 4 -o output/windswept.wav --score-out output/windswept.json
```

[VSCO 2 CE](https://github.com/sgossner/VSCO-2-CE) 관악기 단음, [CBFdataset](https://doi.org/10.5281/zenodo.5744336)의 플러터 텅잉 독립 주법 녹음, Freesound의 음계·단음을 사용합니다. 레가토는 음계 실연에서 선별했고, 일부는 연주자가 슬러를 따로 표시하지 않았습니다. PhonosUPF의 트럼펫·베이스 클라리넷 플러터 텅잉과 튜바 비브라토는 가공된 녹음입니다. CC BY 3.0·4.0 자료가 포함되므로 배포 시 [크레딧](../synthdive/banks/CREDITS.txt)을 확인하세요.

재빌드하려면 원본 목록에서 기존 오보에 뱅크 참조를 제외한 VSCO WAV 390개, Freesound HQ 미리듣기 12개(`ID.mp3`), CBFdataset 1.2의 `1C_Iso_FT`, `2G_Iso_FT`, `3G_Iso_FT` WAV와 CSV를 같은 폴더에 모읍니다. FFmpeg가 설치된 환경에서 `python3 tools/build_winds.py /path/to/takes`를 실행합니다.

## 스트링 레가토 · 스타카토 · 트레몰로 · 비브라토

`voice`가 `strings`일 때 `articulation`으로 주법을 선택합니다. 네 주법 모두 C2~E6(MIDI 36~88)를 받습니다. 원음이 없는 음높이는 가까운 녹음을 이조합니다. 주법을 생략하면 기존 섹션 지속음을 연주합니다.

| articulation | 수록 구간 | 재생 방식 |
|---|---:|---|
| `legato` | 35 | 첼로·바이올린 음계 실연에서 반음·온음 상행과 하행을 발췌했습니다. 음이 바뀌는 지점을 다음 음표의 시작에 맞춰 섹션 지속음과 섞습니다. |
| `staccato` | 68 | 첼로 17개 음높이마다 약음과 강음, 각각 2테이크를 사용합니다. velocity 78부터 강음이며 같은 음은 테이크를 번갈아 씁니다. 길게 눌러도 한 번만 연주합니다. 기존 `spiccato`와 별도입니다. |
| `tremolo` | 30 | 첼로·비올라·바이올린 섹션의 활을 빠르게 되긋는 소리입니다. 두 강도가 있는 음은 velocity 52~102에서 섞습니다. |
| `vibrato` | 34 | 콘트라베이스와 바이올린 독주의 실제 음높이 흔들림을 살립니다. velocity 78부터 강음으로 바뀝니다. 트레몰로와 비브라토는 긴 음에서 지속 구간을 겹쳐 반복합니다. |

레가토는 같은 `line`의 두 `legato` 음표가 맞닿거나 겹치면 연결됩니다. 앞 음의 릴리즈와 다음 음의 어택 대신 최대 75ms 동안 소리를 겹칩니다. 반복 BGM의 끝과 시작도 연결됩니다. 같은 음 반복, 반음·온음 이외의 도약은 지속음끼리만 연결합니다. 쉼표 뒤에는 새 활로 시작합니다. 독립된 성부마다 다른 `line` 이름을 주면 됩니다. 생략하면 한 성부로 처리하며 그 안에서 동시에 시작하는 음들은 자동 연결에서 제외합니다.

```json
{
  "kind":"sfx", "length":2.8, "room":0.12,
  "events":[
    {"voice":"strings","articulation":"legato","line":"lead","at":0,   "pitch":"C4","duration":0.6},
    {"voice":"strings","articulation":"legato","line":"lead","at":0.6, "pitch":"D4","duration":0.4},
    {"voice":"strings","articulation":"legato","line":"lead","at":1,   "pitch":"Eb4","duration":1.1}
  ]
}
```

```sh
python3 -m synthdive sfx string_legato -o output/string_legato.wav
python3 -m synthdive sfx string_staccato -o output/string_staccato.wav
python3 -m synthdive sfx string_tremolo -o output/string_tremolo.wav
python3 -m synthdive sfx string_vibrato -o output/string_vibrato.wav
python3 -m synthdive bgm chamber --bars 4 -o output/chamber.wav --score-out output/chamber.json
```

렌더 결과의 `string_takes`에는 새 뱅크에서 재생한 [녹음 목록](../synthdive/banks/string_techniques.json)의 키가 표시됩니다. 레가토는 [xserra의 첼로](https://freesound.org/people/xserra/sounds/176099/)(CC BY 4.0), [MTG의 바이올린](https://freesound.org/people/MTG/sounds/356437/)(CC BY 3.0) 음계에서 음이 이어지는 구간을 선별했습니다. 원본에 한 활로 이은 구간이 따로 표시돼 있지 않습니다. 전환 녹음을 쓴 WAV를 배포할 때는 [크레딧](../synthdive/banks/CREDITS.txt)을 포함하세요. 스타카토는 [Karoryfer와 Bigcat의 첼로](https://github.com/sfzinstruments/karoryfer-bigcat.cello), 트레몰로·비브라토와 섹션 지속음은 [VSCO 2 CE](https://github.com/sgossner/VSCO-2-CE)에서 가져왔습니다. 두 라이브러리는 CC0입니다.

재빌드 시 목록의 원본 WAV 132개와 Freesound HQ 미리듣기 파일 `176099.mp3`, `356437.mp3`를 한 폴더에 모아 FFmpeg가 설치된 환경에서 `python3 tools/build_strings.py /path/to/takes`를 실행합니다.

## 베이스 슬랩 · 팝핑 · 고스트 노트

```sh
python3 -m synthdive sfx slap -o output/slap.wav --score-out output/slap.json
python3 -m synthdive sfx pop -o output/pop.wav --score-out output/pop.json
python3 -m synthdive sfx ghost_note -o output/ghost_note.wav --score-out output/ghost_note.json
python3 -m synthdive bgm pocket --bars 4 -o output/pocket.wav --score-out output/pocket.json
```

`finger_bass`와 `pick_bass`는 세 주법의 실연 뱅크를 공유합니다. `articulation`을 생략하면 기존 핑거·피크 단음을 연주합니다. 음명 또는 줄·프렛으로 지정하며, 같은 음을 반복하면 가까운 음역의 여러 녹음을 순서대로 사용합니다.

| articulation | 녹음 수 | MIDI | 연주 |
| --- | ---: | --- | --- |
| `slap` | 14 | 26~43 | 엄지로 때리는 저음 타격 |
| `pop` | 21 | 33~55 | 당겼다 놓은 줄이 프렛에 부딪히는 밝은 타격 |
| `ghost_note` | 104 | 26~55 | 손가락으로 눌러 울림을 막은 짧은 타격. 음정은 손의 위치를 고릅니다. |

```json
{
  "kind": "bgm", "length": 2, "bpm": 106, "room": 0.06,
  "events": [
    {"voice":"finger_bass", "articulation":"slap", "at":0, "string":3, "fret":0, "velocity":105, "duration":0.38},
    {"voice":"finger_bass", "articulation":"ghost_note", "at":0.5, "velocity":98, "duration":0.12},
    {"voice":"finger_bass", "articulation":"pop", "at":0.75, "pitch":"A2", "velocity":93, "duration":0.3},
    {"voice":"finger_bass", "articulation":"ghost_note", "at":1.25, "pitch":"A1", "velocity":72, "duration":0.13}
  ]
}
```

- 슬랩과 팝핑은 실제 타격 구간을 가까운 음에서 이조합니다. 음이 길면 피킹 부분을 건너뛴 Yamaha RBX 핑거 단음과 위상을 맞춰 이어 붙입니다.
- 고스트 노트는 음높이를 바꾸지 않습니다. 강도 1~63과 64~95는 각각 Darkblack의 약한 연주와 강한 연주로, 12개 손 위치에 네 테이크씩 있습니다. 음정을 생략하면 E1 위치를 사용합니다. 강도 96~127은 음정과 무관하게 Fender의 타격 8개를 번갈아 재생합니다.
- 세 주법은 독립 이벤트입니다. `moves`, `muted: true`, `vibrato_cents`, `bend_semitones`와 함께 사용하지 않습니다. 같은 줄의 다음 타격이 이전 릴리스를 끊습니다.
- 렌더 결과의 `bass_takes`에서 선택된 녹음 이름을 확인할 수 있습니다. [원본과 추출 구간](../synthdive/banks/bass_techniques.json)에 파일명 또는 Freesound ID와 시작·종료 시각을 기록했습니다.

추가한 베이스 녹음은 모두 CC0입니다. [Karoryfer Black And Blue Basses](https://shop.karoryfer.com/pages/free-black-and-blue-basses)의 고스트 노트와 [Ken Smith](https://freesound.org/people/hkutluay/sounds/147299/), [Charvel](https://freesound.org/people/CVLTIV8R/sounds/799415/), [Fender Jazz Bass](https://freesound.org/people/GRD-music-/packs/23245/) 실연에서 분리한 타격을 사용합니다. Freesound 녹음의 개별 슬랩·팝핑·고스트 구분은 청음에 따른 분류입니다. `pocket`의 일렉기타는 별도 CC BY 4.0 자료이므로 배포할 때 [크레딧](../synthdive/banks/CREDITS.txt)을 포함하세요.

재빌드하려면 원본 목록의 Darkblack WAV와 Freesound HQ 미리듣기 MP3(파일명은 소리 ID.mp3)를 한 폴더에 모으고 `python3 tools/build_bass.py /path/to/takes`를 실행합니다. 렌더링에는 원본이나 FFmpeg가 필요 없습니다.

## 일렉기타 풀밴드 세션 재현

저장소 루트에서 실행하면 내장 샘플과 [세션 악보](../examples/guitar)로 E단조, 112 BPM, 8마디 연주를 재현합니다. 기본 명령은 `output/guitar/tap_master.wav`를 만듭니다. 기존 작업 파일은 필요 없습니다. `-o`로 출력 폴더를 바꿀 수 있습니다.

```sh
python3 -m examples.guitar.render
python3 -m examples.guitar.render --take tap_long
python3 -m examples.guitar.render --take all
```

| `--take` | 들어 볼 부분 |
|---|---|
| `legato` | 한 번 피킹한 뒤 같은 줄에서 이어지는 해머온, 풀오프와 슬라이드 |
| `wah`, `pinch` | 벤딩을 따라 열리는 와 페달과 피킹 하모닉스, 폭이 커진 비브라토 |
| `dive`, `dive_alt` | 7.05초의 다이브밤. 후자는 16.26초에 한 번 더 내려갔다가 루프 첫 박에 복귀 |
| `tap` (기본), `tap_long` | [기본 악보](../examples/guitar/tap.json)는 5.75초부터 18음, [긴 버전](../examples/guitar/tap_long.json)은 4.53초부터 34음. 두 버전의 [프렛과 시각](../examples/guitar/TAB.txt)을 비교할 수 있습니다. |
| `all` | 위 버전 전체와 초기 더블트래킹 리프(`double.wav`), 반주 7개 스템(`rhythm/`), 초기 솔로와 8개 스템(`first/`) |

각 버전의 `_master.wav`는 공통 반주 `band.wav`와 `_lead.wav`를 0 dB로 합친 48 kHz, 24비트 스테레오 루프입니다. 초기 반주와 초기 솔로는 각 폴더의 스템끼리 합칩니다. `_DI.wav`에는 페달을 걸기 전의 연주가 담겨 있습니다. `_controls.mid`는 노트 없이 와(CC4)와 해당 버전의 암 동작(피치 벤드 ±36반음)을 담습니다. DI에는 이미 암이 적용됐으므로 와만 연결하세요.

다이브밤을 바꾸려면 같은 시각의 `picking`과 `pinch_harmonic` 두 이벤트에서 `whammy`를 함께 수정합니다. 태핑은 `moves`의 `tap`과 `strength`로 조정합니다. 음을 옮겼다면 와의 `position`도 확인하세요. [세션 크레딧](../examples/guitar/CREDITS.txt)에 녹음 출처와 변경 내역이 있습니다.

## 일렉기타 단음 피킹 · 고스트 노트 · 파워코드

`pick_riff`는 E2 단음을 짧게 반복하다가 고스트 노트와 파워코드를 섞는 112 BPM 기타 독주입니다. `--seed`로 피킹 세기와 박자를 조금씩 바꿀 수 있습니다.

`pick_band`는 같은 리프를 좌우 두 번의 연주로 펼친 풀밴드 편곡입니다. 낮은 단음은 팜뮤트로 끊고 몇몇 강박에서는 옆줄의 5도도 짧게 칩니다. 피크 베이스가 3·7마디에서 C2에서 D2로 슬라이드하고 드럼은 4·8마디에 탐 필인을 넣습니다. 악보의 `parts`에서 `guitars`, `bass`, `kick`, `kit`의 레이어 음량과 잔향을 따로 조절할 수 있습니다. 팜뮤트에는 EG-IPT 녹음(CC BY 4.0)을 쓰므로 배포할 때 [크레딧](../synthdive/banks/CREDITS.txt)을 포함하세요.

`pick_solo`는 `pick_band` 위에 독립된 `lead` 파트를 얹습니다. 1마디에서 D4를 E4까지 밀어 올리는 슬라이드가 5마디에 한 옥타브 위에서 돌아옵니다. 벤딩 직전에는 뮤트한 두 줄을 긁고, 긴 음에는 비브라토를 더합니다. 짧은 구간은 한 번의 피킹에 여러 프렛을 연결하며, 8마디에서는 한 번 당긴 줄을 그대로 풉니다. 리드의 기본 톤은 [studio_lead](#일렉기타-페달과-레가토)입니다.

```sh
python3 -m synthdive bgm pick_solo --bars 8 -o output/pick_solo.wav --score-out output/pick_solo.json
python3 -m synthdive bgm pick_band --bars 8 -o output/pick_band.wav --score-out output/pick_band.json
python3 -m synthdive bgm pick_riff --bars 8 -o output/pick_riff.wav --score-out output/pick_riff.json
python3 -m synthdive sfx picking -o output/picking.wav
python3 -m synthdive sfx guitar_ghost -o output/guitar_ghost.wav
python3 -m synthdive sfx power_chord -o output/power_chord.wav
```

`voice`는 `electric_guitar`로 설정합니다. 주법을 생략하면 기존 Gibson SG 단음을 사용합니다.

| `articulation` | 연주 방법 |
|---|---|
| `picking` | E2–C6 단음입니다. `velocity` 1~32, 33~64, 65~96, 97~127에 서로 다른 실연을 씁니다. 같은 음역과 강도 안에서 연주 순서대로 녹음 4개를 돌려 쓰고, `release`가 있으면 손을 뗄 때의 소리를 섞습니다. |
| `ghost_note` | `string`과 `fret`으로 한 줄을 지정합니다. `pitch`만 쓰면 해당 음을 가장 낮은 프렛에서 낼 수 있는 줄을 고릅니다. 둘 다 생략하면 여러 줄을 긁는 소리가 납니다. 이때 1~64, 65~96, 97~127에 각각 다른 그룹을 쓰며 각 그룹과 개별 줄에 녹음이 5개씩 있습니다. 원래 속도로 최대 160ms 재생하며 `duration`을 생략할 수 있습니다. 베이스 시연 프리셋 이름은 그대로 `ghost_note`입니다. |
| `power_chord` | 근음, 완전5도, 옥타브를 한 번에 긁습니다. 예를 들어 E5 파워코드는 `pitch: "E2"`로 E2·B2·E3를 냅니다. 근음 범위는 E2–C5입니다. `include_octave: false`로 두 줄만 치면 근음을 F5까지 올릴 수 있습니다. |

- `direction`이 `down`(기본)이면 낮은 줄부터, `up`이면 높은 줄부터 칩니다. 첫 줄에서 마지막 줄까지의 시간인 `strum_ms`는 0~80ms이며 `duration`보다 짧아야 합니다. 생략하면 강하게 칠수록 빨라집니다. 다음 줄마다 벨로시티가 5씩 작아지고 모든 줄에서 동시에 손을 뗍니다.
- 줄·프렛으로 파워코드를 지정할 때는 근음에서 가는 쪽으로 연속된 줄을 씁니다. 각 줄의 프렛은 0~20이며 같은 시간에 그 줄을 다시 칠 수 없습니다. `picking`은 줄·프렛으로 지정하면 `moves`와 `vibrato_cents`를 지원합니다. 이동 중에는 처음 친 줄의 릴리스 샘플을 생략합니다. `ghost_note`와 `power_chord`는 두 필드를 지원하지 않습니다. 세 주법 모두 `muted`와 함께 쓰지 않습니다.
- `drive`를 올리면 줄을 합친 신호에 한 번에 앰프와 스피커 효과를 겁니다. 파트 이펙트가 없는 악보에서 `drive`와 `room`이 0이면 픽업 소리만 들립니다. 아래 예시는 6번 줄에서 강약을 번갈아 치고, 줄을 막아 긁은 뒤 A5와 G5 파워코드로 이어집니다.

```json
{
  "kind": "bgm", "length": 4, "bpm": 112, "room": 0.1,
  "events": [
    {"voice":"electric_guitar","articulation":"picking","string":6,"fret":0,"at":0,"duration":0.38,"velocity":108,"drive":0.56},
    {"voice":"electric_guitar","articulation":"picking","string":6,"fret":0,"at":0.5,"duration":0.18,"velocity":60,"drive":0.56},
    {"voice":"electric_guitar","articulation":"ghost_note","at":0.75,"velocity":66,"drive":0.56,"duration":0.18},
    {"voice":"electric_guitar","articulation":"power_chord","pitch":"A2","at":1,"duration":1.25,"velocity":114,"strum_ms":12,"drive":0.56},
    {"voice":"electric_guitar","articulation":"power_chord","pitch":"G2","at":2.5,"duration":1.2,"velocity":91,"direction":"up","include_octave":false,"drive":0.56}
  ]
}
```

[Karoryfer Shinyguitar](https://github.com/sfzinstruments/karoryfer.shinyguitar/tree/57243cca85277dbcc120ce17c6178032f93c80f3)의 일렉기타 픽업 녹음(CC0)을 사용합니다. 단음은 16개 기준음 중 가까운 녹음을 이조하며, 안정된 구간의 음정을 기준으로 보정해 피킹 직후의 변화를 살립니다. 렌더 결과의 `picking_takes`를 [원본 파일 목록](../synthdive/banks/picking.json)과 대조할 수 있습니다. 재빌드할 때만 FFmpeg와 원본 저장소가 필요합니다. `python3 tools/build_picking.py /path/to/karoryfer.shinyguitar`를 실행하세요.

## 일렉기타 벤딩 · 팜뮤트 · 트레몰로 피킹

```sh
python3 -m synthdive sfx bend -o output/bend.wav --score-out output/bend.json
python3 -m synthdive sfx palm_mute -o output/palm_mute.wav --score-out output/palm_mute.json
python3 -m synthdive sfx tremolo_picking -o output/tremolo_picking.wav --score-out output/tremolo_picking.json
python3 -m synthdive bgm overdrive --bars 4 -o output/overdrive.wav --score-out output/overdrive.json
```

`electric_guitar`의 `articulation`으로 선택합니다. 음명 또는 줄·프렛으로 연주할 수 있습니다. `moves`는 일반 줄·프렛 이벤트와 줄·프렛을 지정한 `picking`에서 사용합니다. 줄과 프렛으로 지정한 올림 벤딩에는 `vibrato_cents`(0~100)를 넣을 수 있습니다. 녹음의 첫 벤딩을 그대로 살린 뒤, 줄을 조금씩 풀었다가 목표음으로 되돌리는 폭을 센트 단위로 조절합니다. 파트 이펙트가 없는 악보에서는 `drive`와 `room`을 0으로 설정하면 앰프와 잔향을 끌 수 있습니다. BGM 프리셋에서 선택한 기타 파트의 앰프와 잔향을 끄려면 `--fx dry`를 사용합니다.

| articulation | 녹음 수 | 연주 방식 |
| --- | ---: | --- |
| `bend` | 55 | 반음·온음·한 음 반 올리기, 반음·온음 프리벤드 풀기. 긴 음은 도착한 뒤의 진동만 연결합니다. |
| `palm_mute` | 61 | 브리지·넥·혼합 픽업 녹음을 교대로 사용합니다. 기존 일렉기타의 `muted: true`에도 적용됩니다. |
| `tremolo_picking` | 18 | 녹음 속 불규칙한 피킹 간격과 강세를 유지하고 긴 음은 연주 중간을 반복합니다. 노트가 끝나면 최대 24ms 안에 감쇠합니다. |

```json
{
  "kind": "sfx", "length": 5, "room": 0.15,
  "events": [
    {"voice":"electric_guitar", "articulation":"palm_mute", "at":0, "duration":0.18, "pitch":"E2"},
    {"voice":"electric_guitar", "articulation":"bend", "at":0.35, "duration":1, "string":3, "fret":7, "bend_semitones":2, "vibrato_cents":45},
    {"voice":"electric_guitar", "articulation":"bend", "at":1.55, "duration":1, "string":3, "fret":7, "bend_semitones":-2},
    {"voice":"electric_guitar", "articulation":"tremolo_picking", "at":2.8, "duration":1.5, "pitch":"E4"}
  ]
}
```

`pitch`는 실제로 들리는 출발음입니다. 줄·프렛은 줄을 당기기 전 손가락 위치입니다. 예를 들어 3번 줄 7프렛(D4)에서 `-2`를 주면 처음에 미리 당겨 둔 E4가 들리고 D4로 내려옵니다. 개방현 벤딩은 지원하지 않습니다.

올림 벤딩에 `bend_release_at`을 넣으면 같은 줄의 울림을 유지한 채 원음으로 내려옵니다. 음 시작부터의 상대 시각으로 BGM은 박, 효과음은 초입니다. 녹음의 초기 벤딩이 끝난 뒤로 설정하고 음이 끝날 때까지 65ms 이상을 남겨 두세요. 다시 피킹하며 내리려면 별도의 프리벤드 이벤트를 씁니다.

줄과 프렛으로 지정한 올림 벤딩에서 `vibrato_cents`와 함께 `vibrato_hz`(1~12 Hz, 기본 5.65)와 `vibrato_delay_ms`(피킹 후 0~2000ms)를 조절할 수 있습니다. 대기 시간을 생략하면 녹음의 이조 비율에 따라 약 275ms 뒤부터 비브라토가 시작됩니다.

벤딩에 `pinch_partial`(정수 2~5)을 넣으면 피킹 직후 지정한 배음이 두드러졌다가 줄의 원래 소리로 돌아옵니다. 녹음에서 기본음의 위상을 추적하므로 음을 올리고 흔들고 다시 풀 때도 배음이 함께 움직입니다. 아래 예제에서는 A4를 B4로 당길 때 3배음을 강조합니다.

```json
{
  "kind": "sfx", "length": 2,
  "events": [
    {"voice":"electric_guitar", "articulation":"bend", "string":3, "fret":14,
     "duration":1.45, "velocity":105, "bend_semitones":2, "pinch_partial":3,
     "vibrato_cents":76, "vibrato_hz":6.4, "vibrato_delay_ms":176, "bend_release_at":0.96}
  ]
}
```

| bend_semitones | -2 | -1 | 1 | 2 (기본) | 3 |
| --- | --- | --- | --- | --- | --- |
| 출발 MIDI 범위 | 59–82 | 42–84 | 41–83 | 57–82 | 66–81 |

팜뮤트와 트레몰로 피킹은 MIDI 40~84를 지원합니다. 가장 가까운 실연을 이조하므로 음정에 따라 벤딩 시간과 피킹 속도가 조금 달라집니다. `duration`은 재생 길이를 정합니다. 너무 짧으면 도착음 전에 벤딩이 끝날 수 있습니다. 트레몰로의 개별 피킹은 BPM에 맞춰 양자화하지 않습니다.

출처는 [EG-IPT v1](https://zenodo.org/records/15205644)의 Gibson SG Standard DI 녹음입니다. [제작진의 주법 설명](https://nime.org/proceedings/2025/nime2025_14.pdf) 3.2절을 참고했습니다. 배포 시 [CC BY 4.0 크레딧](../synthdive/banks/CREDITS.txt)을 포함하세요. 렌더 결과의 `electric_takes`는 [주법별 원본 목록](../synthdive/banks/electric_techniques.json)의 키입니다. 재빌드하려면 목록에 적힌 WAV 원본을 한 폴더에 모은 뒤 `python3 tools/build_electric.py /path/to/takes`를 실행하세요.

## 긴 슬라이드와 피킹 하모닉스

| 프리셋 | 연주 | 출력 |
| --- | --- | --- |
| `long_slide` | 일렉기타 1번 줄 5→7프렛, 도착 후 비브라토 | 10초 |
| `bass_slide` | 베이스 4번 줄 10→5프렛 | 10초 |
| `pinch` | 일렉기타의 디스토션과 비브라토가 담긴 피킹 하모닉스 | 10초 |
| `bass_pinch` | 베이스의 피킹 어택과 G4 배음 | 10초 |
| `afterglow` | 피아노, 베이스, 일렉기타의 슬라이드와 피킹 하모닉스 | 82 BPM 루프 |

```sh
python3 -m synthdive sfx long_slide -o output/long_slide.wav --score-out output/long_slide.json
python3 -m synthdive sfx pinch -o output/pinch.wav --score-out output/pinch.json
python3 -m synthdive bgm afterglow --bars 4 -o output/afterglow.wav --score-out output/afterglow.json
```

```json
{
  "kind": "sfx", "length": 10, "room": 0.47, "reverb_seconds": 7.2,
  "events": [{
    "voice": "electric_guitar", "articulation": "pinch_harmonic",
    "pitch": "B5", "duration": 1.65, "release": 5.4, "velocity": 96
  }]
}
```

- `release`는 각 샘플 악기에서 손을 뗀 뒤 감쇠하는 시간으로 0~12초입니다. 같은 줄을 다시 치면 앞 음의 릴리스는 그 시점까지입니다. 하모닉스는 녹음 중 피킹 이후의 진동을 이어 붙여 지속합니다.
- `room`은 전체 잔향량이고 `reverb_seconds`는 잔향이 약 60 dB 감쇠하는 시간으로 0.2~12초입니다. 시간을 생략하면 기존 짧은 룸을 사용합니다. 게임 엔진에서 리버브를 따로 걸려면 `room`을 0으로 설정하세요. 효과음은 `length`까지 출력하고 BGM은 남은 울림을 루프 시작에 합산합니다.
- `pinch_harmonic`의 `pitch`는 **들리는 배음**을 지정합니다. 일렉기타는 E5~A6, 핑거·피크 베이스는 A3~C5입니다. 베이스 두 프로그램은 하모닉스 녹음을 공유합니다. 가까운 녹음을 이조하며 같은 음에 녹음이 두 개 있으면 번갈아 사용합니다. `string`, `fret`, `moves`, `muted`와 함께 쓰지 않습니다.
- 일반 줄·프렛 이벤트의 `vibrato_cents`는 마지막 도착음에서 비브라토의 최대 폭을 조절합니다. 0~100센트이며 기본 0입니다. 일렉기타에서는 일반 줄·프렛 연주와 줄·프렛을 지정한 `picking`에 `vibrato_hz`(1~12 Hz, 기본 5.1)와 `vibrato_delay_ms`(0~2000ms, 기본 150)를 함께 설정할 수 있습니다. 대기 시간은 마지막 음이 시작되는 시점부터 셉니다. 피킹 하모닉스는 녹음의 비브라토를 그대로 사용합니다.
- 줄·프렛으로 연주하는 일반 일렉기타와 벤딩에서 `pick_contact`(0~1, 기본 0)는 앰프 앞에 피크 접촉음과 손을 뗄 때의 소리를 더합니다. 같은 줄을 다시 치면 이전 음의 릴리스와 접촉음이 함께 끊깁니다. `picking`은 자체 피킹 녹음을 쓰므로 이 옵션을 지원하지 않습니다.
- 같은 주법에서 `pickup_texture`(0~1, 기본 0)는 줄을 튕긴 직후부터 실연 녹음의 배음과 마찰음을 섞습니다. 배음은 원래 줄의 음높이를 따라가고, 뮤트한 옆줄과 피크가 스치는 소리는 벤딩을 해도 재생 속도가 일정합니다. 한 번 짚은 음에서 이동 범위가 반음 8개를 넘으면 마찰음과 옆줄 소리만 섞습니다. 녹음을 한 번만 재생해 약 1.12초 안에 원래 음색으로 돌아옵니다. `pick_contact`와 따로 조절할 수 있습니다.
- 줄·프렛을 지정한 일반 일렉기타와 벤딩에서 `sustain_curve`로 음을 끄는 동안의 음높이와 세기를 조절할 수 있습니다. `[시각, 음정 변화(센트), 레벨 변화(dB)]`를 2~64개 지정합니다. 첫 점은 `[0, 0, 0]`이고 시각은 음의 시작부터 BGM은 박, 효과음은 초 단위로 `duration` 안에서 증가해야 합니다. 음정은 ±100센트, 레벨은 −48~+6 dB 범위입니다. 기존 슬라이드와 비브라토 위에 변화를 부드럽게 더한 뒤 앰프를 통과합니다. 예를 들어 두 박 동안 `[[0, 0, 0], [1, 6, -1], [2, -12, -15]]`를 적용하면 첫 박에 음이 살짝 올라가고 다음 박에 음이 낮아지면서 작아집니다.

기타는 [davidkyoku의 실연](https://freesound.org/people/davidkyoku/sounds/133998/) 4구간(CC0), 베이스는 n_audioman의 [D](https://freesound.org/people/n_audioman/sounds/275364/)와 [G](https://freesound.org/people/n_audioman/sounds/275365/) 녹음(CC BY 4.0)을 사용합니다. 배포 시 [크레딧](../synthdive/banks/CREDITS.txt)을 확인하세요. 렌더 결과의 `harmonic_takes`를 [구간 목록](../synthdive/banks/harmonics.json)과 대조할 수 있습니다. 재빌드는 Freesound HQ 미리듣기 파일을 각각 `133998.mp3`, `275364.mp3`, `275365.mp3`로 준비하고 `python3 tools/build_harmonics.py /path/to/takes`를 실행합니다.

### 트레몰로 암과 다이브밤

일렉기타 단음(`picking`)이나 피킹 하모닉스(`pinch_harmonic`)에 `whammy`를 넣으면 한 번 피킹한 음을 이어서 내리고 올릴 수 있습니다. 아래 예시는 배음이 먼저 들린 뒤 두 옥타브 떨어졌다가 원음 위로 살짝 올라가고, 암을 놓으면서 짧게 떨립니다.

```json
{
  "kind": "sfx", "length": 2,
  "events": [{
    "voice": "electric_guitar", "articulation": "pinch_harmonic",
    "pitch": "A5", "duration": 1.7, "release": 0.18, "velocity": 98,
    "whammy": [[0, 0], [0.17, 0], [0.44, -5], [0.8, -24], [0.91, -23],
               [1.29, 2], [1.43, -0.6], [1.5, 0.3], [1.59, 0]]
  }]
}
```

- 각 점은 `[피킹 후 경과 시간, 원음 대비 반음 수]`입니다. 효과음은 초, BGM은 박 단위입니다. `[0, 0]`으로 시작해 `duration` 안에서 시간이 증가하도록 2~512개를 지정합니다. 음정 범위는 −36~+7반음입니다.
- 마지막 점의 높이가 릴리스까지 유지됩니다. 원음으로 복귀하려면 마지막 높이를 0으로 두세요. 깊이 누르면 줄 장력이 약해질 때의 음정 흔들림과 프렛 잡음도 더해집니다.
- 원음과 배음을 겹칠 때는 두 이벤트의 시작 시각과 `whammy`를 맞추세요. `moves`, `vibrato_cents`와는 한 이벤트에서 같이 쓸 수 없습니다. 암으로 만드는 비브라토는 곡선에 직접 그립니다.

## 일렉기타와 실연 전환음

```sh
python3 -m synthdive bgm electric --bars 4 -o output/electric.wav --score-out output/electric.json
```

`electric`은 `legato`와 같은 편곡을 Gibson SG Standard 넥 픽업으로 연주합니다. 이벤트의 `voice`를 `electric_guitar`로 두면 음명과 줄·프렛 방식 모두 사용할 수 있습니다. `drive`는 일렉기타 전용이며 0은 클린 DI, 1은 최대 포화입니다. 프리셋은 0.43을 씁니다. 기타 두 대는 서로 독립적입니다.

| 파트 | 일반 단음 | 슬라이드 | 해머온 | 풀오프 |
| --- | --- | --- | --- | --- |
| electric_guitar | EG-IPT 넥 픽업 25음 | EG-IPT 10개 | EG-IPT 13개 | EG-IPT 14개 |
| electric_guitar | E2–C6 | Gibson SG 넥 픽업 | 0.28초 |
| acoustic_guitar | 나일론 기타 | 일렉기타 전환음 혼합 | 일렉기타 전환음 혼합 | 일렉기타 전환음 혼합 |
| finger_bass / pick_bass | Yamaha RBX | Charvel 상·하행 | Rickenbacker 4001 핑거 4개 | 일렉기타 저음현의 풀오프를 낮춰 혼합 |

지정한 음정과 이동 방향에 가장 가까운 실연 구간을 골라 속도와 음높이를 조정하고, 기존 단음과 겹쳐 연결합니다. 긴 슬라이드는 중간 구간에 실연이 들어갑니다. 같은 피치라도 현별 녹음을 전부 보유한 것은 아닙니다. 일렉기타의 줄별 초기 감쇠는 로컬 Ample Guitar SC 연습 렌더 720개의 단음 구간에서 측정한 초기·후기 음량 비율을 참고했습니다. 렌더 원본은 포함하지 않습니다.

**배포 시 출처 표기**. 새 주법과 일렉기타에는 CC BY 자료가 포함됩니다. 해당 WAV를 게임에 넣을 때 [크레딧](../synthdive/banks/CREDITS.txt)을 게임의 음원 출처에 함께 넣으세요. 렌더 결과의 `attributions`와 WAV 옆의 `.credits.txt`에 실제로 쓴 녹음의 표기 문구만 나옵니다([음원 라이선스와 크레딧](#음원-라이선스와-크레딧)). `credits`는 전체 출처 파일의 경로입니다. `transition_takes`는 선택한 전환음 목록, `adaptations`는 다른 악기의 전환음을 섞은 항목입니다. [원본별 목록](../synthdive/banks/sources.json)에서 사용한 파일명을 확인할 수 있습니다.

- [EG-IPT v1](https://doi.org/10.5281/zenodo.15205644), Fiorini 외 3인, CC BY 4.0
- [Project16의 베이스 해머온](https://freesound.org/people/Project16/packs/10120/), Freesound에 개별 공개된 CC BY 3.0 녹음 4개
- CVLTIV8R의 [상행](https://freesound.org/people/CVLTIV8R/sounds/799403/)과 [하행](https://freesound.org/people/CVLTIV8R/sounds/799401/) 베이스 슬라이드, CC0

재빌드할 때는 원본 목록의 EG-IPT WAV와 Freesound HQ MP3(소리 ID.mp3)를 한 폴더에 준비하고 `python3 tools/build_techniques.py /path/to/takes`를 실행합니다. 일반 렌더링은 인터넷 연결이나 FFmpeg가 필요 없습니다.

## 기타와 베이스의 왼손 주법

`legato`는 기타와 베이스가 함께 연주하는 94 BPM 프리셋입니다. 3마디에서 기타 두 줄이 함께 슬라이드하고, 5마디부터 피크 베이스로 바뀝니다.

```sh
python3 -m synthdive bgm legato --bars 8 -o output/legato.wav --score-out output/legato.json
```

한 줄을 한 번 튕긴 뒤 손가락만 움직이려면 `pitch` 대신 `string`, `fret`, `moves`를 지정합니다. 아래 예제는 2번 줄 3프렛에서 시작해 5프렛으로 밀고 6프렛을 두드린 뒤 5프렛으로 돌아옵니다.

```json
{
  "kind": "sfx", "length": 2.3, "room": 0.08,
  "events": [{
    "voice": "acoustic_guitar", "string": 2, "fret": 3,
    "duration": 1.9, "velocity": 88,
    "moves": [
      {"at": 0.34, "technique": "slide", "fret": 5, "slide_ms": 105},
      {"at": 0.80, "technique": "hammer_on", "fret": 6, "strength": 0.9},
      {"at": 1.18, "technique": "pull_off", "fret": 5}
    ]
  }]
}
```

- 표준 튜닝에서 1번 줄이 가장 가늡니다. 기타는 1번부터 E4, B3, G3, D3, A2, E2입니다. `finger_bass`와 `pick_bass`는 G2, D2, A1, E1입니다. 프렛은 0(개방현)부터 20까지이며 악기 음역 상한도 적용됩니다.
- 이벤트의 `at`은 곡 시작 기준입니다. 각 이동의 `at`은 첫 피킹 기준으로 초(sfx) 또는 박(bgm) 단위입니다. `duration`은 이동까지 포함합니다. 이동은 시간순으로 최대 64개이며 각 전환 전후에는 12ms 이상을 남깁니다. `strength`는 전환 강도이며 0.1~1.5, 기본 1입니다.
- `slide`는 양쪽 모두 프렛을 누른 상태에서 위아래로 이동합니다. `slide_ms`는 15~1500ms이며 생략하면 이동 거리에 따라 정합니다. `hammer_on`은 더 높은 프렛으로, `pull_off`는 개방현을 포함해 더 낮은 프렛으로만 이동합니다.
- 일렉기타의 `tap`은 피킹하는 손으로 같은 줄의 더 높은 프렛을 찍습니다. 해머온 실연 샘플에 프렛 충격음과 두 손 사이의 짧은 공명, 처음에 살짝 높아졌다 내려오는 음정을 더합니다. `strength`로 타격 강도를 조절하고, 손가락을 뗄 때는 `pull_off`로 돌아갈 프렛을 지정합니다.
- 다른 줄을 함께 연주할 때는 이벤트를 나눕니다. 같은 줄에 지정한 두 이벤트는 겹칠 수 없으며 앞 음의 릴리스는 다음 타격 전에 끝납니다. 두 베이스 음색은 같은 줄을 공유합니다. 기존 `pitch` 이벤트는 줄을 점유하지 않습니다. `muted` 스트로크에는 이동을 넣을 수 없습니다.
- [MODX M Data List의 기타 파형 목록](https://data.yamaha.com/files/download/other_assets/9/2574209/MODX-M_data_list_En_B0.pdf#page=68)을 참고했습니다. 단음의 어택과 지속 구간을 분리하고 실제 전환음을 연결합니다. MODX 파형은 포함하지 않습니다.

### 투핸드 태핑

아래 예시는 2번 줄 10프렛을 한 번만 피킹합니다. 왼손으로 13프렛을 해머온한 다음 오른손으로 17프렛과 20프렛을 번갈아 찍습니다. 각 태핑 뒤에 풀링오프로 낮은 음을 다시 울립니다. 끝의 두 음을 왼손으로 연주하는 동안 오른손은 다음 피킹을 준비할 수 있습니다.

```json
{
  "kind": "sfx", "length": 1.2,
  "events": [{
    "voice": "electric_guitar", "articulation": "picking",
    "string": 2, "fret": 10, "duration": 1, "release": 0.12, "velocity": 98,
    "moves": [
      {"at": 0.14, "technique": "hammer_on", "fret": 13},
      {"at": 0.26, "technique": "tap", "fret": 17, "strength": 1.1},
      {"at": 0.38, "technique": "pull_off", "fret": 10, "strength": 0.8},
      {"at": 0.47, "technique": "hammer_on", "fret": 13},
      {"at": 0.56, "technique": "tap", "fret": 20, "strength": 1.2},
      {"at": 0.67, "technique": "pull_off", "fret": 13},
      {"at": 0.75, "technique": "pull_off", "fret": 10}
    ]
  }]
}
```

## 스트링 · 기타 · 베이스 · 드럼

`trail`은 네 파트를 모두 들을 수 있는 프리셋입니다. 첫 8마디에서 전반의 핑거 베이스와 피치카토가 후반에 피크 베이스와 스피카토로 바뀝니다. `list` 명령은 음역과 드럼 타격 이름도 JSON으로 반환합니다.

| voice | 음역 | 연주 방식 | 기본 release |
| --- | --- | --- | --- |
| strings | C2–E6 | 첼로·비올라·바이올린 섹션을 음역에 따라 선택하고 velocity 52~102에서 약음과 강음 녹음을 섞습니다. 긴 음은 활 소리 중간을 겹쳐 반복합니다. | 0.58초 |
| pizzicato | C2–E6 | 현을 손으로 뜯습니다. 강도 2단계, 같은 음 반복 시 두 녹음을 교대합니다. | 0.34초 |
| spiccato | C2–E6 | 활을 튕겨 짧게 켭니다. 피치카토와 같은 방식으로 강도와 반복을 처리합니다. | 0.29초 |
| electric_guitar | E2–C6 | Gibson SG 넥 픽업 | 0.28초 |
| acoustic_guitar | E2–C6 | 나일론 현 클래식 기타 | 0.32초 |
| finger_bass | D1–C3 | Yamaha RBX 전기 베이스, 손가락 연주 | 0.14초 |
| pick_bass | D1–C3 | 같은 악기의 피크 연주 | 0.12초 |

기타와 베이스는 `velocity`로 음량과 밝기를 조절합니다. `muted: true`는 일렉기타에 팜뮤트 녹음을 사용하고 어쿠스틱 기타와 베이스의 고역과 울림을 빨리 감쇠시킵니다. 베이스는 원음이 모노이고 높은 음역은 가장 가까운 원음을 이조합니다. 기존 `bass`는 신스 베이스입니다.

`strum`은 낮은 줄부터 적은 음 1~6개를 개별 이벤트로 변환합니다. `up=True`는 높은 줄부터 치며 `spread`는 첫 줄과 마지막 줄의 시차입니다. 시간은 악보 단위로 지정합니다.

```python
from synthdive import strum, render

events = strum(["D3", "A3", "D4", "F#4"], 0, 1.45, spread=.06)
events += strum(["A3", "D4", "F#4"], 1.5, .4, up=True, muted=True)
events += [
    {"voice": "strings", "pitch": "A4", "duration": 1.7, "velocity": 63},
    {"voice": "finger_bass", "pitch": "D2", "duration": 1.1},
    {"voice": "drums", "piece": "kick"},
    {"voice": "drums", "piece": "open_hat", "at": .5, "velocity": 58},
    {"voice": "drums", "piece": "closed_hat", "at": 1, "velocity": 67},
]
render(dict(kind="bgm", bpm=96, length=2, room=.13, events=events), "output/band.wav")
```

### 드럼 키트

`voice: "drums"`의 `piece`로 악기와 주법을 선택합니다. `velocity`는 1~127입니다. `duration`을 생략하면 실연 길이대로 재생하고, 지정하면 그 시점까지 재생합니다. 효과음은 초, BGM은 박 단위입니다. `pitch`, `end_pitch`, `attack`, `release`는 받지 않습니다.

| piece | 주법과 녹음 |
| --- | --- |
| `snare`, `cross_stick`, `rimshot` | 일반 스네어, 크로스 스틱, 기본 림샷 |
| `snare_ghost` | 약한 타격 8개. 강도 1~63과 64~127에서 각각 네 테이크를 번갈아 사용합니다. |
| `open_rimshot`, `closed_rimshot` | Ludwig Black Beauty의 울리는 림샷과 짧게 막은 림샷 |
| `flam` | 한 번에 녹음한 두 타격. 기본은 강도별 네 테이크입니다. `flam_ms`를 지정하면 25~62ms에서 가장 가까운 실연 간격을 우선합니다. |
| `snare_roll` | 일정한 롤을 세 가지 강도로 녹음했습니다. 원음보다 긴 `duration`에서는 중간의 연속 타격만 겹쳐 잇습니다. |
| `roll_build` | 연주자가 직접 세게 쳐 가는 롤입니다. 강도 1~63은 약 5.6초, 64~127은 약 3.1초입니다. 짧게 지정하면 뒷부분이 잘립니다. |
| `closed_hat`, `loose_hat`, `open_hat` | 닫은 상태, 느슨하게 연 상태, 완전히 연 상태의 스틱 타격 |
| `pedal_hat`, `open_close_hat` | 발로 닫는 소리, 열린 상태로 친 뒤 닫는 연속 동작 |
| `kick`, `low_tom`, `high_tom`, `crash`, `ride` | 킥, 탐 두 종류, 크래시와 라이드 |

```sh
python3 -m synthdive sfx snare_ghost -o output/snare_ghost.wav
python3 -m synthdive sfx rimshot -o output/rimshot.wav
python3 -m synthdive sfx flam -o output/flam.wav
python3 -m synthdive sfx snare_roll -o output/snare_roll.wav
python3 -m synthdive sfx hi_hat -o output/hi_hat.wav
python3 -m synthdive bgm backbeat --bars 4 -o output/backbeat.wav --score-out output/backbeat.json
```

`backbeat`은 `pocket`의 베이스·기타에 새 드럼을 얹은 106 BPM 루프입니다. `flam`의 `at`은 첫 타격의 위치입니다. 두 번째 타격까지 들리려면 간격보다 긴 재생 시간을 남겨 두세요.

```json
{
  "kind": "bgm", "bpm": 106, "length": 4,
  "events": [
    {"voice":"drums", "piece":"open_hat", "at":0, "velocity":81},
    {"voice":"drums", "piece":"pedal_hat", "at":0.5, "velocity":75},
    {"voice":"drums", "piece":"snare_ghost", "at":0.75, "velocity":52},
    {"voice":"drums", "piece":"flam", "at":1, "velocity":96, "flam_ms":35},
    {"voice":"drums", "piece":"snare_roll", "at":2, "duration":1.5, "velocity":80},
    {"voice":"drums", "piece":"open_rimshot", "at":3.5, "velocity":102}
  ]
}
```

[MODX 레퍼런스 매뉴얼 141쪽](https://data.yamaha.com/files/download/other_assets/2/1192582/modx_en_rm_c0.pdf#page=141)의 Alternate Group 방식을 참고해 다음 하이햇 타격이 이전 울림을 끊습니다. 반복 경계에도 적용됩니다. 닫는 시점을 직접 정하려면 `open_hat` 다음에 `pedal_hat`을 놓으세요. 킥은 콘서트 베이스 드럼을 낮춰 감쇠시켰고 크래시와 라이드는 서로 다른 서스펜디드 심벌의 스틱 타격입니다.

추가한 드럼 녹음 26개는 CC0입니다. [pjcohen의 고스트 노트](https://freesound.org/people/pjcohen/sounds/46567/)와 림샷, [CVLTIV8R의 브라스 스네어](https://freesound.org/people/CVLTIV8R/packs/43639/), VCSL의 약한 스네어 타격·롤·하이햇을 사용합니다. 렌더 결과의 `drum_takes`는 이번에 추가한 주법에 사용된 [녹음 구간 목록](../synthdive/banks/drum_techniques.json)의 키입니다. 프레임 위치는 32 kHz 기준입니다. [원본 출처](../synthdive/banks/CREDITS.txt)의 Freesound HQ MP3를 소리 ID.mp3로 준비한 뒤 `python3 tools/build_drum_techniques.py /path/to/VCSL /path/to/previews`로 재빌드합니다.

### 새 악기 원음과 재빌드

기존 스트링·나일론 기타·베이스 단음과 드럼은 다음 CC0 라이브러리에서 선별했습니다. MODX 내장 음원은 사용하지 않았습니다.

- [VSCO 2 Community Edition](https://github.com/sgossner/VSCO-2-CE/tree/440300901dfe9275fd84e0b7763af1f8443ae62e)의 Strings 아래 Cello, Viola, Violin Section
- [FreePats Spanish Classical Guitar](https://github.com/freepats/spanish-classical-guitar/tree/6f4eb1b092acc88f5448cea1a0001bd07b971af8)의 samples
- [FreePats Electric Bass YR](https://github.com/freepats/electric-bass-YR/tree/8dcb7ea9116f417273ef8c030d15e7b3aa654301)의 samples/finger, samples/pick
- [VCSL](https://github.com/sgossner/VCSL/tree/7f9e4b50cf48d03092cbcb8091c77bc67cd81409)의 Bass Drum 1, Snare Drum Modern 3, Tom 1·2, Hi-Hat Cymbal, Suspended Cymbal 1·2

동봉한 뱅크를 다시 만들 때는 FFmpeg를 설치하고 아래처럼 원음 폴더를 지정하세요.

```sh
python3 tools/build_band.py /path/to/VCSL /path/to/VSCO-2-CE /path/to/spanish-classical-guitar/samples /path/to/electric-bass-YR/samples
```

## 금관 · 목관 · 팀파니

관현악 편성에 쓰는 실제 단음 녹음입니다. 악보에서 `voice`를 아래 이름으로 지정하고 음높이는 실제 들리는 음으로 적습니다(이조 악기도 실음).

| voice | 음역 | 연주 방식 | 기본 release |
| --- | --- | --- | --- |
| horn | A#1–G5 | F 호른 지속음 | 0.22초 |
| trumpet | E3–D6 | 트럼펫 지속음 | 0.18초 |
| trombone | A#1–A#4 | 테너 트롬본 지속음 | 0.2초 |
| tuba | E1–D4 | 튜바 지속음 | 0.22초 |
| flute | B3–C7 | 플루트 비브라토 지속음 | 0.2초 |
| oboe | A#3–G6 | 오보에 비브라토 지속음 | 0.18초 |
| clarinet | D3–G6 | 클라리넷 지속음 | 0.2초 |
| bassoon | A#1–D#5 | 바순 지속음 | 0.2초 |
| timpani | D2–A3 | 팀파니 5대의 타격. 같은 음 반복 시 두 녹음을 교대합니다. | 1.6초 |

- 기본 관악기 지속음은 스트링처럼 velocity 52~102에서 약음과 강음 녹음을 섞습니다. 녹음이 한 강도뿐인 음(플루트 전체, 호른 D5·F5, 트롬본 A#1·C#2, 튜바 F1·D4, 바순 D#5 원음)은 velocity가 낮을수록 고역을 줄입니다. 원음보다 긴 음은 녹음 중간을 겹쳐 반복합니다.
- 호른은 C4와 D5 사이에 원음이 없어 그 사이 음을 최대 7반음 이조합니다.
- 관악기의 음이 끝나면(`duration`이 지난 뒤) 같은 녹음에서 연주자가 숨을 멈춘 순간부터의 실제 끝소리가 0.04초에 걸쳐 이어집니다. 끝소리의 크기는 그 순간의 음량에 맞춥니다. 대부분 0.1~0.3초 안에 20 dB 줄고 길이는 최대 0.7초이며, `release`가 그보다 짧으면 `release` 끝에서 0이 되도록 줄입니다. 홀의 잔향까지 들으려면 `release`를 0.4초 이상으로 적습니다. 끝소리를 쓸 수 없는 원음 넷(클라리넷 D3 약음·F3 강음·D6 강음, 튜바 A#3 약음)은 예전처럼 지속음을 줄여 끝냅니다.
- 끝소리는 [관악기 주법](#관악기-주법)의 `legato`와 `vibrato`에도 붙습니다. 레가토로 이어진 음 사이에는 나오지 않고 줄의 마지막 음(쉼표 앞)에서만 나옵니다. 주법 녹음에는 가장 가까운 원음의 끝소리를 음높이에 맞춰 씁니다. `staccato`는 녹음 자체의 끝을 쓰고, `flutter_tonguing`은 섞이는 지속음 쪽에만 붙습니다.
- 팀파니는 velocity 84 이상에서 강타 녹음을 쓰고, 가장 낮은 드럼은 한 강도뿐입니다. 드럼의 실제 음을 가까운 평균율 음(F2, B2, D3, E3, G3)으로 맞춰 저장했습니다. 기본 타격의 `duration`은 울림을 줄이기 시작할 때까지의 시간입니다. [팀파니 세부 주법](#팀파니--콘서트-베이스-드럼--오케스트라-심벌)에서 롤과 크레셴도 등 실제 연주를 선택할 수 있습니다.

원음은 [VSCO 2 Community Edition](https://github.com/sgossner/VSCO-2-CE/tree/440300901dfe9275fd84e0b7763af1f8443ae62e)([CC0](https://creativecommons.org/publicdomain/zero/1.0/))의 Brass/F Horn/sus, Brass/Trumpet/sus, Brass/Tenor Trombone/sus, Brass/Tuba/sus, Woodwinds/Flute/susvib, Woodwinds/Oboe/Vib, Woodwinds/Clarinet/susLong, Woodwinds/Bassoon/sus, Percussion/Timpani입니다. 사용한 파일 이름은 `synthdive/banks/sources.json`에 있습니다. 다시 만들 때는 FFmpeg를 설치하고 아래처럼 실행하세요.

```sh
python3 tools/build_orchestra.py /path/to/VSCO-2-CE
python3 tools/build_orchestra.py /path/to/VSCO-2-CE endings
```

두 번째 명령은 이미 만든 관악 뱅크는 두고 끝소리 뱅크(`wind_endings.npz`, 139개)만 다시 만듭니다.

## 피아노 · 하프 · 마림바

`nocturne`과 `grove`는 같은 8마디 선율을 두 편성으로 연주합니다. 기존 `drift`와 `pursuit`의 전자음은 유지했습니다. 악보에서 `voice`를 다음 악기로 지정하면 효과음과 BGM 모두에서 실제 스테레오 단음 녹음을 사용합니다.

| voice | 지원 음역 | 타건 강도별 녹음 | 기본 release |
| --- | --- | --- | --- |
| piano | A0–G7 | 1–57, 58–97, 98–127 | 0.42초 |
| harp | A1–C#7 | 1–82, 83–127 | 0.85초 |
| marimba | F2–C7 | 1–57, 58–97, 98–127. 최고 두 샘플은 약음과 중음이 같은 녹음을 씁니다. | 0.48초 |

- `velocity`는 1~127 정수이며 기본값은 80입니다. 녹음을 선택하고 상대 음량을 조절합니다. `gain`은 선택한 음색의 음량만 바꿉니다. 단음만 출력하면 전체 피크 정규화가 음량 차이를 줄입니다.
- `duration`은 건반을 누르는 시간입니다. `release`는 손을 뗀 뒤 감쇠하는 시간으로 0~12초입니다. 피아노는 C6 이하의 원본 건반에 별도 댐퍼 녹음을 더합니다. 실제 녹음이 끝나면 소리는 멈춥니다. 페달을 쓰지 않는 피아노는 최대 6초, 하프는 5초, 마림바는 3초 분량의 원음을 사용하며 이조에 따라 길이가 달라집니다.
- `room`은 프로젝트 전체의 공간 잔향량입니다. 0~1이며 기본값은 0입니다. BGM은 릴리스와 잔향을 다음 반복에 이어 붙입니다. 효과음은 프로젝트 끝에서 잘리므로 length에 여유를 주세요.
- 샘플 악기는 `end_pitch`를 지원하지 않습니다. 기본 attack은 0.0004초입니다. 기본 신스에는 `velocity`와 `release`를 지정하지 마세요. 합성 보컬은 두 필드를 모두 지원합니다.

예를 들어, 다음 효과음은 부드러운 하프에 마림바를 얹습니다.

```json
{
  "kind": "sfx", "length": 1.8, "room": 0.15,
  "events": [
    {"voice": "harp", "pitch": "D4", "duration": 0.7, "velocity": 66},
    {"voice": "marimba", "at": 0.12, "pitch": "A4", "duration": 0.38, "velocity": 88}
  ]
}
```

### 음원 출처와 재빌드

[Yamaha MODX CFX Concert 설계 설명](https://yamahasynth.com/learn/modx-series-synthesizers/performance-basics-i-mastering-modx/)에서 음역·강도별 레이어와 건반 해제 음향을 참고했습니다. MODX 음원이나 프로그램 데이터는 포함하지 않습니다.

실제 단음은 Versilian Studios의 [VCSL](https://github.com/sgossner/VCSL/tree/7f9e4b50cf48d03092cbcb8091c77bc67cd81409)에서 가져왔습니다([CC0](https://creativecommons.org/publicdomain/zero/1.0/)). Grand Piano, Steinway B의 NoSus와 Rel, Concert Harp, Marimba 녹음을 선별해 저역 잡음과 시작 여백을 다듬고 음량을 조정했습니다. 뱅크는 32 kHz 스테레오 16비트 PCM을 NumPy 압축 형식으로 저장합니다. 일반 렌더링은 동봉된 뱅크를 그대로 사용합니다. 원음을 다시 가공할 때만 FFmpeg와 위 네 폴더를 준비하고 `python3 tools/build_banks.py /path/to/VCSL`을 실행하세요.

## 생활 녹음 (foley)

문, 스위치, 열쇠, 바람, 벌레 소리 같은 실제 환경 녹음 44개를 `voice: "foley"`로 씁니다. 녹음을 그대로 트는 대신 일부만 잘라 속도와 음색을 바꾸고 여러 겹으로 쌓아 새 효과음을 만듭니다. 신스·악기 이벤트와 한 악보에 섞을 수 있습니다.

| 필드 | 의미 |
| --- | --- |
| clip | 아래 표의 녹음 이름입니다. 필수입니다. |
| start | 녹음 안에서 재생을 시작할 위치(초)입니다. 기본 0입니다. `python3 -m synthdive list`의 `foley.<clip>.hits`가 타격 시점 목록이니, 그보다 0.004초쯤 앞을 지정하면 원하는 타격만 골라낼 수 있습니다. |
| duration | 생략하면 녹음 끝까지 재생합니다. 환경음(ambient)은 녹음보다 길게 지정하면 교차 페이드로 이어 붙여 반복합니다. 단발음은 녹음이 끝나면 멈춥니다. |
| rate | 재생 속도 0.25~4입니다. 높이면 작고 가벼운 물체, 낮추면 크고 무거운 물체처럼 들립니다. |
| lowpass, highpass | 20~20000 Hz 차단 주파수입니다. 한 녹음에서 날카로운 접촉음만, 또는 낮은 몸통 울림만 남길 때 씁니다. |
| lowpass_end, highpass_end | 지정하면 차단 주파수가 이벤트 처음부터 끝까지 이 값으로 미끄러집니다. |
| resonance | 0~1입니다. lowpass 차단 주파수 부근을 최대 24 dB 강조해 휘파람 같은 울림을 만듭니다. |
| swell, swell_depth, swell_cutoff | swell은 물결 주기(0.02~20 Hz)입니다. 소리가 가장 작은 지점에서 시작해 밀려왔다 빠집니다. swell_depth(0~1, 기본 0.5)는 음량이 줄어드는 깊이, swell_cutoff(0~4옥타브)는 물결에 맞춰 차단 주파수가 오르내리는 폭입니다. |
| decay | 지수 감쇠 시간(초)입니다. 0.005~0.02면 긴 소리의 머리만 남아 클릭이 됩니다. |
| reverse | true면 재생 구간을 뒤집습니다. |
| attack, release, gain, pan, at | 다른 음색과 같습니다. release 기본값은 0.02초입니다. pitch, velocity는 쓰지 않습니다. |

`click` 프리셋은 마우스 클릭의 첫 접촉음(고역), 전등 스위치 몸통(중역), 나무 두드림(저역)을 2 ms 안에 겹칩니다. 저장한 악보에서 층을 바꿔 다른 재질의 버튼을 만들 수 있습니다.

```sh
python3 -m synthdive sfx click --seed 3 -o output/click.wav --score-out output/click.json
python3 -m synthdive render - -o output/heavy_button.wav <<'JSON'
{
  "kind": "sfx", "length": 0.2,
  "events": [
    {"voice": "foley", "clip": "key_press", "duration": 0.04, "highpass": 1500, "decay": 0.008},
    {"voice": "foley", "clip": "door_latch", "start": 0.2, "duration": 0.12, "rate": 1.6, "decay": 0.03, "gain": 0.6},
    {"voice": "foley", "clip": "drawer", "duration": 0.15, "rate": 0.7, "lowpass": 400, "decay": 0.04, "gain": 0.5},
    {"voice": "sine", "pitch": 140, "end_pitch": 70, "duration": 0.08, "gain": 0.25}
  ]
}
JSON
```

| clip | 분류 | 내용 | 길이(초) | 대응하는 MODX 파형 | 원본 (Freesound, CC0) |
| --- | --- | --- | --- | --- | --- |
| drip | Nature | 물방울 | 1.226 |  | [diogorusso](https://freesound.org/people/diogorusso/sounds/612596/) |
| pebble | Nature | 자갈 충돌 | 0.309 |  | [kevinklang](https://freesound.org/people/kevinklang/sounds/843547/) |
| wind | Nature | 바람 (반복) | 6.315 |  | [paf60](https://freesound.org/people/paf60/sounds/767148/) |
| leaves | Nature | 나뭇잎 바람 (반복) | 8.0 |  | [Nox_Sound](https://freesound.org/people/Nox_Sound/sounds/546759/) |
| rain | Nature | 창가 빗소리 (반복) | 4.992 | RainLoop | [RadioWaffle](https://freesound.org/people/RadioWaffle/sounds/877437/) |
| crickets | Nature | 밤 귀뚜라미 (반복) | 8.0 |  | [cyberthilop](https://freesound.org/people/cyberthilop/sounds/561326/) |
| cicada | Nature | 매미 (반복) | 8.0 |  | [LinaManjarrez](https://freesound.org/people/LinaManjarrez/sounds/562838/) |
| birds | Nature | 새소리 (반복) | 7.051 | Bird | [Gerent](https://freesound.org/people/Gerent/sounds/558730/) |
| stream | Nature | 시냇물 (반복) | 8.0 | Stream | [dankri2](https://freesound.org/people/dankri2/sounds/394304/) |
| fire | Nature | 모닥불 (반복) | 8.0 |  | [chloeg830](https://freesound.org/people/chloeg830/sounds/565304/) |
| seashore | Nature | 파도 (반복) | 8.0 | Seashore | [jake.lee](https://freesound.org/people/jake.lee/sounds/587127/) |
| thunder | Nature | 천둥 | 6.0 | Thunder | [roboroo](https://freesound.org/people/roboroo/sounds/436794/) |
| swarm | Nature | 벌떼 (반복) | 6.247 | Swarm | [Frederik_Sunne](https://freesound.org/people/Frederik_Sunne/sounds/421726/) |
| heartbeat | Nature | 심장 박동 | 5.13 | Heart Beat | [unfa](https://freesound.org/people/unfa/sounds/860298/) |
| rainmaker | Nature | 레인스틱 | 6.0 | Rainmaker | [Guitarrantul](https://freesound.org/people/Guitarrantul/sounds/687094/) |
| shower | Ambient | 샤워 물소리 (반복) | 8.0 | Shower | [vmgraw](https://freesound.org/people/vmgraw/sounds/235624/) |
| applause | Ambient | 박수 (반복) | 7.424 | Applause | [Kubuzz](https://freesound.org/people/Kubuzz/sounds/334941/) |
| door_latch | Moving | 문 닫힘·걸쇠 | 0.799 |  | [chewiesmissus](https://freesound.org/people/chewiesmissus/sounds/213404/) |
| door_open | Moving | 문 열고 닫기 | 2.895 |  | [Barnface](https://freesound.org/people/Barnface/sounds/333249/) |
| door_creak | Moving | 문 삐걱임 | 2.233 | Door Squeak | [o_ciz](https://freesound.org/people/o_ciz/sounds/475485/) |
| door_knock | Moving | 문 노크 | 0.588 |  | [Flem0527](https://freesound.org/people/Flem0527/sounds/629987/) |
| keys | Moving | 열쇠 꾸러미 | 2.055 |  | [timgormly](https://freesound.org/people/timgormly/sounds/145383/) |
| drawer | Moving | 서랍 닫기 | 1.094 |  | [RutgerMuller](https://freesound.org/people/RutgerMuller/sounds/50735/) |
| glass | Moving | 유리잔 부딪힘 | 0.281 | Glass | [BogumilaMerc](https://freesound.org/people/BogumilaMerc/sounds/835833/) |
| pen | Moving | 볼펜 딸깍 | 3.0 |  | [Caitlin_100](https://freesound.org/people/Caitlin_100/sounds/365512/) |
| paper | Moving | 종이 바스락 | 3.0 |  | [keweldog](https://freesound.org/people/keweldog/sounds/181774/) |
| footstep | Moving | 나무 바닥 발소리 | 0.409 |  | [SoundsAreGr8](https://freesound.org/people/SoundsAreGr8/sounds/340983/) |
| wood_creak | Moving | 마루 삐걱임 | 0.754 |  | [Rudmer_Rotteveel](https://freesound.org/people/Rudmer_Rotteveel/sounds/502505/) |
| match | Moving | 성냥 긋기 | 1.394 |  | [scalywhale](https://freesound.org/people/scalywhale/sounds/423811/) |
| zipper | Moving | 지퍼 | 0.45 |  | [florian_reinke](https://freesound.org/people/florian_reinke/sounds/63519/) |
| coin | Moving | 동전 떨어짐 | 1.21 |  | [Flem0527](https://freesound.org/people/Flem0527/sounds/630018/) |
| wood_tap | Moving | 나무 두드림 | 0.376 |  | [AidanSounds](https://freesound.org/people/AidanSounds/sounds/704935/) |
| bottle_cap | Moving | 병뚜껑 | 1.75 |  | [Crovic](https://freesound.org/people/Crovic/sounds/661724/) |
| helicopter | Moving | 헬리콥터 통과 | 6.0 | Helicopter | [Wonko_7](https://freesound.org/people/Wonko_7/sounds/723158/) |
| police | Moving | 경찰 사이렌 (반복) | 8.0 | Police | [TitanKaempfer](https://freesound.org/people/TitanKaempfer/sounds/746302/) |
| gunshot | Moving | 권총 총성 | 0.62 | Gunshot | [morganpurkis](https://freesound.org/people/morganpurkis/sounds/371440/) |
| bomb | Moving | 폭발 | 3.565 | Bomb | [V-ktor](https://freesound.org/people/V-ktor/sounds/482993/) |
| tape_rewind | Moving | 테이프 되감기 | 2.176 | Tape Rewind | [Hajisounds](https://freesound.org/people/Hajisounds/sounds/679970/) |
| switch_on | Electronic | 전등 스위치 켜기 | 0.171 |  | [tbrook](https://freesound.org/people/tbrook/sounds/348225/) |
| switch_off | Electronic | 전등 스위치 끄기 | 0.147 |  | [ChrisTutorials](https://freesound.org/people/ChrisTutorials/sounds/440499/) |
| mouse | Electronic | 마우스 클릭 | 0.436 |  | [pbimal](https://freesound.org/people/pbimal/sounds/534104/) |
| key_press | Electronic | 키보드 키 | 0.411 |  | [esperri](https://freesound.org/people/esperri/sounds/119134/) |
| phone_ring | Electronic | 옛 전화벨 | 6.0 | TelRing | [robotjay](https://freesound.org/people/robotjay/sounds/275163/) |
| phone_tone | Electronic | 전화 신호음 | 4.038 | Telephone | [Anonio82](https://freesound.org/people/Anonio82/sounds/770125/) |

분류는 Yamaha MODX의 Sound FX 하위 분류(Nature, Ambient, Moving, Electronic, Sci-Fi)를 따랐고 `list` 출력의 `category`로도 확인할 수 있습니다. Sci-Fi는 녹음이 아니라 신스 음색의 영역이라 비워 두었습니다. MODX Data List의 S.EFX 파형 가운데 실제 녹음 19개에는 모두 대응하는 클립이 있습니다. "(반복)" 표시가 있는 클립은 duration을 길게 주면 이어 붙는 환경음입니다. 여기에 녹음이 아닌 합성 원료 `white_noise`와 `pink_noise`(각 8초, 반복 가능)를 clip으로 쓸 수 있습니다.

### 노이즈로 바람과 파도 만들기

Yamaha MODX는 실제 환경 녹음을 스무 개 남짓만 싣고([Data List](https://usa.yamaha.com/files/download/other_assets/2/1192592/modx_en_dl_d0.pdf)의 S.EFX 파형: Seashore, Stream, RainLoop, Thunder, Bird, Door Squeak 등), 나머지는 White Noise·Pink Noise 파형을 필터와 느린 엔벨로프로 움직여 만듭니다. 같은 방식으로 `gust`는 공명 저역 필터가 한 번의 물결을 타는 분홍 노이즈에 실제 나뭇잎 녹음을 얹고, `surf`는 파도 몸통(분홍 노이즈)과 물거품(백색 노이즈) 두 층에 시냇물 녹음을 깔았습니다. MODX의 음원이나 프로그램 데이터는 포함하지 않습니다.

```json
{
  "kind": "sfx", "length": 6,
  "events": [
    {"voice": "foley", "clip": "pink_noise", "duration": 5.5, "lowpass": 420, "highpass": 110,
     "resonance": 0.55, "swell": 0.2, "swell_depth": 0.9, "swell_cutoff": 2.2, "attack": 0.5, "release": 0.5},
    {"voice": "foley", "clip": "door_creak", "at": 2, "rate": 0.8, "gain": 0.5, "lowpass": 6000, "lowpass_end": 1200}
  ]
}
```

### 생활 녹음 출처와 재빌드

모든 녹음은 [Freesound](https://freesound.org)에 [CC0](https://creativecommons.org/publicdomain/zero/1.0/)로 공개된 것이며, 녹음별 원제와 올린 사람, 주소는 `synthdive/banks/foley.json`에 있습니다. 뱅크는 Freesound의 고음질 Ogg 미리듣기를 32 kHz 모노 16비트로 변환해 앞뒤 무음을 자르고 피크를 맞춘 것입니다. 원본 무손실 파일은 Freesound 로그인이 필요해 쓰지 않았습니다. 다시 만들려면 FFmpeg를 준비하고 `python3 tools/build_foley.py`를 실행하세요. 내려받기 전에 각 페이지의 CC0 표기를 확인하고, 표기가 바뀐 녹음이 있으면 중단합니다.

## 파트 프리셋

이벤트에 `voice` 대신 `part`를 쓰면 음 하나가 여러 음색으로 동시에 연주됩니다. 파트는 레이어 목록이고, 레이어마다 음색, 음역, 세기 범위, 옥타브, 음량, 좌우 위치를 가집니다. 렌더 전에 각 이벤트가 조건에 맞는 레이어 수만큼의 일반 이벤트로 펼쳐지므로 결과는 손으로 겹쳐 적은 악보와 같습니다.

```json
{
  "kind": "bgm", "bpm": 120, "length": 8, "room": 0.3,
  "parts": {
    "lead": {"layers": [
      {"voice": "strings", "pan": -0.26, "release": 0.3},
      {"voice": "flute", "octave": 1, "gain": 0.7, "note_limit": ["C4", "C6"]},
      {"voice": "spiccato", "gain": 0.5, "velocity_limit": [100, 127]}
    ]}
  },
  "events": [
    {"at": 0, "duration": 2, "part": "lead", "pitch": "D5", "velocity": 90, "gain": 0.66},
    {"at": 2, "duration": 2, "part": "tutti_melody", "pitch": "F5", "velocity": 104, "gain": 0.66}
  ]
}
```

| 레이어 필드 | 의미 |
| --- | --- |
| voice | 필수입니다. 드럼 키트는 `piece`도 함께 적습니다. |
| note_limit | `[낮은 음, 높은 음]`입니다. 이벤트에 적은 음이 이 안에 있을 때만 연주합니다. 겹치지 않게 나누면 건반 분할이 됩니다. |
| velocity_limit | `[1~127, 1~127]`입니다. 이벤트의 velocity가 이 안에 있을 때만 연주합니다. |
| octave, transpose | 옥타브 -3~3, 반음 -11~11만큼 옮겨 연주합니다. |
| gain, pan | 이벤트의 gain에 곱하고 pan에 더합니다. |
| velocity_offset | 이벤트의 velocity에 더합니다. 결과는 1~127로 제한됩니다. |
| release, attack, articulation, line, muted, drive, piece, direction, strum_ms, include_octave | 이벤트가 같은 필드를 적지 않았을 때의 기본값입니다. |

- 레이어는 악기의 실제 음역 밖에서는 연주하지 않습니다. 한 옥타브 위 플루트 겹침은 플루트 최고음을 넘으면 빠지고 나머지 레이어만 남습니다. 어떤 레이어도 연주하지 않는 음은 오류입니다.
- 이벤트의 나머지 필드는 모든 레이어에 그대로 전달됩니다. 합성 보컬을 제외한 기본 신스 레이어에는 velocity와 release를, 드럼 레이어에는 pitch, attack, release를 전달하지 않습니다.
- `parts`에 정의한 이름이 내장 파트와 같으면 악보의 정의를 씁니다. 이벤트 수 제한 4096개는 펼친 뒤의 개수에 적용됩니다.
- 오류 메시지의 `events[n]`은 펼치기 전 악보의 순서입니다.

### 파트 이펙트

파트에 `effects`를 적으면 그 파트의 모든 레이어를 합친 소리에만 이펙트가 걸립니다. 다른 파트와 `voice`로 적은 이벤트는 그대로입니다. 음색 하나에 걸려면 레이어가 하나인 파트를 만듭니다. 내장 파트는 `layers` 없이 `effects`만 적어도 됩니다.

```json
{
  "kind": "bgm", "bpm": 100, "length": 8, "room": 0.3, "reverb_seconds": 2.4,
  "parts": {
    "far_horn": {"layers": [{"voice": "horn"}], "effects": {"reverb_send": 2, "lowpass": 5000}},
    "violins_flute": {"effects": {"chorus": 0.4, "delay": 1.5, "delay_feedback": 0.3, "delay_mix": 0.2}}
  },
  "events": [
    {"at": 0, "duration": 4, "part": "far_horn", "pitch": "D4", "velocity": 70},
    {"at": 4, "duration": 2, "part": "violins_flute", "pitch": "A5", "velocity": 90}
  ]
}
```

| effects 필드 | 의미 |
| --- | --- |
| reverb_send | 프로젝트의 `room` 잔향에 이 파트를 보내는 양의 배율입니다. 0~4이며 기본 1입니다. 0이면 잔향 없이 가깝게, 크면 멀리 들립니다. `room`이 0이면 효과가 없습니다. |
| lowpass, highpass | 차단 주파수 20~20000 Hz입니다. 옥타브당 12 dB로 깎고 차단 주파수에서 3 dB 줄어듭니다. |
| chorus | 0~1입니다. 좌우에 12~20 ms 늦은 복사본을 하나씩 섞어 소리를 넓힙니다. 1이면 복사본과 원음이 같은 크기입니다. |
| delay | 메아리 간격입니다. bgm은 박, sfx는 초 단위이며 0.01~600입니다. |
| delay_mix | 첫 메아리의 크기입니다. 0~1이며 기본 0.3입니다. |
| delay_feedback | 메아리마다 줄어드는 비율입니다. 0~0.9이며 기본 0이면 메아리는 한 번입니다. |

- 처리 순서는 필터, [페달 체인](#일렉기타-페달과-레가토), 기존 코러스, 메아리, 공통 잔향입니다.
- BGM에서는 메아리와 필터의 꼬리가 다음 반복의 처음으로 이어집니다. 효과음은 프로젝트 끝에서 잘리므로 `length`에 메아리가 들어갈 시간을 더하세요.
- 이펙트가 있는 파트마다 프로젝트 길이만큼의 버퍼를 하나 더 씁니다. 60초 프로젝트에서 파트당 약 46 MB입니다.

### 일렉기타 페달과 레가토

BGM의 일렉기타는 길이와 무관하게 파트별로 줄 소리를 합쳐 [Pick Band 스튜디오](../examples/guitar/studio.py)의 앰프와 스피커 캐비닛을 통과시킵니다. 리듬과 리드가 나뉜 곡에서는 두 파트의 앰프가 독립적으로 작동합니다. [비교판](../examples/song_form/README.md)에서 이전 톤과 비교할 수 있습니다. 기존 JSON 악보, 주법 효과음과 외부 DI 녹음에는 이 기본 설정을 덧붙이지 않습니다.

| 기본 톤 | 사용 파트 | 효과 순서 |
| --- | --- | --- |
| `studio_lead` | `electric` 및 `pick_solo`, `overdrive`의 리드 | 오버드라이브 → 앰프 → 핑퐁 딜레이 → 플레이트 |
| `studio_rhythm` | `pick_solo`, `overdrive`의 리듬 기타와 `pick_riff`, `pick_band` | 오버드라이브 → 앰프 → 짧은 룸 |
| `jpop_clean` | `jpop`의 엇박 기타 | 낮은 게인의 앰프 → 코러스 → 짧은 룸 |
| `britpop_lead` | `britpop`의 리드 | 오버드라이브 → 앰프 → 113ms 딜레이 → 플레이트 |
| `britpop_rhythm` | `britpop`의 리듬 기타 | 앰프 → 느린 코러스 → 룸 |
| `jrock_solo` | `jrock`의 리드 | 스튜디오 앰프 → 22ms 딜레이 → 점8분음표 핑퐁 딜레이 → 플레이트 |
| `jrock_stack` | `jrock`의 리듬 기타 | 오버드라이브 → 밀폐형 4×12 → 짧은 룸 |
| `britrock_lead` | `britrock`의 리드 | 스튜디오 앰프 → 22ms 딜레이 → 점8분음표 핑퐁 딜레이 → 플레이트 |
| `britrock_rhythm` | `britrock`의 리듬 기타 | 오버드라이브 → 2×12 → 짧은 룸 |
| `studio_clean` | `afterglow`의 리드 | 낮은 게인의 앰프 → 코러스 → 플레이트 |
| `studio_blues` | `blues` | 앰프 → 96ms 딜레이 → 룸 |
| `studio_funk` | `pocket`, `backbeat` | 낮은 게인의 앰프 → 짧은 룸 |

`britrock`과 `jrock`에는 짧은 악절부터 전곡까지 리드 기타의 줄과 프렛을 지정했습니다. [새 곡과 이전 곡 비교](../examples/song_form/README.md#band)에서 합주와 주선율을 전환해 들어 보세요. 브릿락 34마디의 미–파♯–미는 한 번의 벤딩과 릴리스로 잇습니다. 제이락 17마디에서는 첫 줄 2프렛에서 5프렛까지 미끄러지고 7프렛을 해머온으로 짚습니다. 20마디에 온음 벤딩과 풀링오프를 차례로 연주합니다. 기존 제이락의 `jrock_lead`, `jrock_rhythm`도 계속 선택할 수 있습니다. 녹음 출처는 WAV 옆 `.credits.txt`에 기록됩니다.

[록 기타 조정 가이드](composition/rock-guitar.md)에서 피킹과 벤딩, 긴 고음의 질감을 따로 점검하는 방법과 같은 연주에서 음색만 바꿔 듣는 예제를 확인할 수 있습니다.

`--fx`를 여러 번 쓰면 적은 순서대로 연결합니다. `jpop`에서는 클린 기타, `pick_solo`에서는 리드, `pick_band`에서는 좌우 리듬 기타, `pick_riff`와 기타 효과음에서는 일렉기타에 걸립니다. `sample`로 불러온 WAV에도 쓸 수 있습니다.

```sh
python3 -m synthdive bgm pick_solo -o output/lead.wav --score-out output/lead.json
python3 -m synthdive bgm pick_solo --fx-part guitars --fx phase_crunch -o output/rhythm.wav
python3 -m synthdive bgm pick_riff --fx wah --fx overdrive --fx amp --fx delay -o output/funk.wav
python3 -m synthdive sfx bend --fx rotary_clean --tail 3 -o output/rotor.wav
python3 -m synthdive sample di.wav --fx surf_tremolo --tail 3 -o output/surf.wav
python3 -m synthdive render output/lead.json -o output/edited.wav
```

- `amp`는 입력 EQ, 3배 오버샘플링한 두 단계의 포화 처리, 캐비닛 EQ 순으로 작동합니다. `cabinet`의 기본값은 `studio`입니다. 제이락에서 쓰는 `closed_4x12`는 저음 공진을 살리고 중저역을 덜어 낸 밀폐형 캐비닛을 EQ로 표현합니다. 브릿락의 `vintage_2x12`는 910 Hz 부근을 낮춰 리프의 중음이 튀는 것을 줄입니다. `gain`은 0.1~60(기본 23), `level_db`는 −36~6 dB(기본 −14)입니다.
- `--fx`는 해당 파트의 기존 `drive`와 `effects`를 교체하고 공통 룸 전송을 끕니다. `--fx dry`는 단독으로 사용합니다. 플래그를 생략하면 프리셋의 원래 설정을 따릅니다. `sfx`와 `sample`의 `--tail`은 메아리가 남을 시간을 초 단위로 덧붙입니다. 전체 길이는 최대 120초입니다.
- 조합 프리셋은 `singing_lead`(오버드라이브·핑퐁 딜레이·플레이트), `phase_crunch`(페이저·오버드라이브·룸), `touch_funk`(터치 와·오버드라이브·짧은 딜레이), `rotary_clean`(약한 드라이브·빠른 로터리·홀), `surf_tremolo`(드라이브·트레몰로·플레이트)입니다. `python3 -m synthdive list`의 `guitar_fx`에 설정이 나옵니다.
- 직접 편집하려면 악보의 `parts.파트명.effects.chain`에 최대 12개를 순서대로 넣습니다. 모든 이펙트에 `bypass: true` 또는 `mix: 0`을 주면 해당 단계가 꺼집니다. `mix`는 원음 0부터 효과음 1까지의 선형 혼합비입니다. 기본값은 페이저 0.5, 코러스 0.4, 딜레이 0.25, 리버브 0.2, 나머지 1입니다.
- 아래 악보의 첫 구절은 한 번만 피킹합니다. 2번 줄에서 12→15→12프렛을 해머온과 풀오프로 연결하고 17프렛으로 미끄러진 뒤 비브라토를 넣습니다. 다음 벤딩은 오른손으로 다시 치지 않고 줄을 풀어 원음으로 돌아옵니다.

```json
{
  "kind": "bgm", "length": 8, "bpm": 112,
  "parts": {
    "lead": {
      "layers": [{"voice":"electric_guitar", "release":0.08}],
      "effects": {"chain":[
        {"type":"wah", "mode":"pedal", "position":[[0,0.2],[1.5,0.9],[3,0.4],[5.5,1],[8,0.2]]},
        {"type":"overdrive", "drive":0.66, "tone":0.6},
        {"type":"phaser", "period":8, "mix":0.28},
        {"type":"delay", "time":0.75, "mode":"ping_pong", "feedback":0.32, "mix":0.19},
        {"type":"reverb", "style":"plate", "decay":1.9, "mix":0.14}
      ]}
    }
  },
  "events":[
    {"part":"lead", "at":0, "duration":3.54, "articulation":"picking", "string":2, "fret":12,
     "velocity":101, "vibrato_cents":32, "moves":[
       {"technique":"hammer_on", "at":0.45, "fret":15},
       {"technique":"pull_off", "at":0.77, "fret":12},
       {"technique":"slide", "at":1.12, "fret":17, "slide_ms":125}
     ]},
    {"part":"lead", "at":3.52, "duration":2.82, "articulation":"bend", "string":1, "fret":15,
     "velocity":108, "bend_semitones":2, "vibrato_cents":48, "bend_release_at":1.8}
  ]
}
```

| `type` | 조절 항목과 기본 동작 |
|---|---|
| `overdrive` | 비대칭 포화와 스피커 필터. `drive` 0~1, `tone` 0~1, `level_db` −24~12 dB. |
| `phaser` | 4단 올패스 필터. `center_hz` 160~1600 Hz, `feedback` −0.85~0.85. 기본 0.48 Hz. |
| `rotary` | 저음 드럼과 고음 혼을 다른 속도로 반대 방향으로 돌립니다. `speed`는 `slow` 또는 `fast`, `width`와 `depth`는 0~1입니다. |
| `wah` | `mode`는 피킹 세기를 따르는 `touch`(기본, `sensitivity` 0.1~30), 주기적으로 움직이는 `auto`(기본 1.6 Hz), `pedal`입니다. 페달은 `position`을 0~1의 값이나 시간순인 `[시각, 위치]` 배열로 지정합니다. `direction`은 `up` 또는 `down`, `q`는 0.5~12, `low_hz`는 100~2000, `high_hz`는 400~6000입니다. |
| `tremolo` | 피킹을 반복하지 않고 음량을 바꿉니다. `wave`는 `sine`, `triangle`, `square` 중 하나이며 기본 4.5 Hz입니다. |
| `chorus` | 좌우에 각각 지연 시간이 변하는 신호를 섞습니다. 기본 0.75 Hz입니다. |
| `delay` | `time` 0.01~600(기본 0.75) 또는 `ms` 1~4000. `feedback`은 0~0.9입니다. `mode`는 양 채널을 유지하는 `stereo` 또는 모노로 합쳐 왼쪽부터 번갈아 울리는 `ping_pong`입니다. |
| `reverb` | 공통 `room`과 독립된 스테레오 잔향입니다. `style`은 `plate`, `room`, `hall`입니다. `decay` 0.2~12초, `predelay_ms` 0~250ms, `tone` 0~1입니다. |

`phaser`, `tremolo`, `chorus`는 변조 깊이 `depth`와 좌우 위상차 `spread`(0~1)를 지원합니다. 세 효과와 오토 와의 속도는 `rate_hz`(0.05~16 Hz) 또는 한 주기 길이 `period`(0.05~64)로 정합니다. `period`, 딜레이 `time`, 페달 시각은 BGM에서 박, 효과음에서 초입니다. 루프에서는 변조가 정수 주기로 맞춰집니다. 페달 자동화는 처음과 끝 위치를 같게 맞추면 매끄럽습니다.

[Yamaha MODX Reference Manual의 파트별 라우팅](https://data.yamaha.com/files/download/other_assets/2/1192582/modx_en_rm_c0.pdf#page=76)과 [로터리 속도 및 와 페달 제어 예시](https://data.yamaha.com/files/download/other_assets/2/1192582/modx_en_rm_c0.pdf#page=101)를 참고했습니다. 음향 처리는 NumPy로 자체 구현했으며 MODX의 음원, 프리셋 데이터, DSP 코드를 포함하지 않습니다.

### 내장 파트

내장 파트는 `python3 -m synthdive list`의 `parts`에 분류, 적는 음역(`range`), 모든 레이어가 함께 울리는 음역(`full`), 레이어별 음역과 함께 나옵니다. 적는 음은 가장 위 성부입니다. 음량 비율은 예제 곡의 스템 측정값에서 가져왔고 귀로 맞춘 값은 아닙니다. [ikusa.py](../ikusa.py)가 내장 파트와 악보에 정의한 파트를 함께 씁니다.

| part | 분류 | 적는 음역 | 전부 겹치는 음역 | 레이어 |
| --- | --- | --- | --- | --- |
| `violins_octaves` | Strings | C2–E7 | C3–E6 | strings, strings −1옥타브 |
| `string_bass` | Strings | C2–E6 | C2–E6 | pizzicato, strings |
| `horn_cellos` | Brass | A#1–E6 | C2–G5 | horn, strings |
| `trumpet_violins` | Brass | C2–E6 | E3–D6 | trumpet, strings |
| `tuba_basses` | Brass | E1–E6 | C2–D4 | tuba, strings |
| `flute_oboe` | Woodwind | A#3–C7 | B3–G6 | oboe, flute |
| `flute_clarinet_octaves` | Woodwind | B3–G7 | D4–C7 | flute, clarinet −1옥타브 |
| `bassoon_cellos` | Woodwind | A#1–E6 | C2–D#5 | bassoon, strings |
| `violins_flute` | Ensemble | C2–C7 | B3–E6 | strings, flute |
| `violins_woodwinds` | Ensemble | C2–G6 | A#3–C6 | strings, oboe, flute +1옥타브 |
| `tutti_melody` | Ensemble | C2–C7 | B3–D6 | strings, trumpet, flute, horn −1옥타브 |
| `orchestral_run` | Ensemble | C2–G7 | D4–E6 | strings, flute, clarinet −1옥타브 |
| `flute_piano` | Keys | A0–G7 | B3–C7 | flute, piano |
| `tx81z_bass` | Keys | C1–C4 | C1–C4 | tx81z_init_ea1, tx81z_dirty_grand |
| `tx81z_split` | Keys | C2–C7 | 없음(분할) | tx81z_clavisynth (C2–B2), tx81z_fm_piano와 tx81z_piano_1 (C3–C7) |
| `bass_piano_split` | Keys | D1–G7 | 없음(분할) | finger_bass (D1–B2), piano (C3–G7) |
| `timpani_accent` | Percussion | D2–A3 | D2–A3 | timpani, drums (kick, velocity 100 이상) |

## 하우스 킥 · 베이스 · 전환 효과음

Night Ferry에서 직접 합성한 18개 음색을 `voice: "sampler"`로 연주합니다. `sample`에 아래 이름을 쓰면 외부 WAV나 별도 스크립트가 필요 없습니다. [8마디 예제](../examples/house.json)는 124 BPM에서 전환 효과음을 늘리고 두 베이스를 겹쳐 연주합니다.

```sh
python3 -m synthdive render examples/house.json -o output/house.wav
```

| 용도 | `sample` 이름 | 소리 |
| --- | --- | --- |
| 킥 | `house.anchor`, `house.deck` | 드롭용 킥과 저음·고음을 덜어낸 도입부용 킥 |
| 베이스 | `house.rubber`, `house.growl` | 중앙의 모노 서브 베이스와 스테레오 FM 베이스. 두 음색 모두 A1 기준 |
| 전환 | `house.spray`, `house.foam`, `house.lift` | 노이즈 상승, 하강, E3에서 두 옥타브 상승하는 신스 |
| 짧은 효과 | `house.dive`, `house.suck` | 저음이 떨어지는 효과와 끝으로 갈수록 커지는 역방향 노이즈 |
| 드럼 | `house.hands`, `house.snare`, `house.block` | 클랩, 스네어, 림 타격음 |
| 하이햇·퍼커션 | `house.tick`, `house.open`, `house.sand`, `house.splash` | 닫힌 하이햇, 열린 하이햇, 셰이커, 심벌 |
| 신스 | `house.horizon`, `house.chirp` | 넓게 퍼지는 톱니파와 짧은 리드 |

다음 한 마디는 매 박에 킥을 치고 엇박에 베이스를 넣습니다. `pitch`를 바꾸면 두 베이스가 함께 이조됩니다.

```json
{
  "kind": "bgm", "bpm": 128, "length": 4,
  "parts": {
    "bounce": {"layers": [
      {"voice": "sampler", "sample": "house.rubber", "gain": 0.6},
      {"voice": "sampler", "sample": "house.growl", "gain": 0.55}
    ]}
  },
  "events": [
    {"at": 0, "voice": "sampler", "sample": "house.anchor"},
    {"at": 0.5, "part": "bounce", "pitch": "E1", "duration": 0.4},
    {"at": 1, "voice": "sampler", "sample": "house.anchor"},
    {"at": 1.5, "part": "bounce", "pitch": "E1", "duration": 0.4},
    {"at": 2, "voice": "sampler", "sample": "house.anchor"},
    {"at": 2.5, "part": "bounce", "pitch": "G1", "duration": 0.4},
    {"at": 3, "voice": "sampler", "sample": "house.anchor"},
    {"at": 3.5, "part": "bounce", "pitch": "B1", "duration": 0.4}
  ]
}
```

- `spray`, `foam`, `lift`의 원래 길이는 128 BPM에서 16박(7.5초)입니다. 다른 BPM에서도 네 마디에 맞추려면 `{"voice":"sampler","sample":"house.spray","mode":"stretch","duration":16}`을 BGM 이벤트로 넣으세요. 기본 `classic` 모드는 재생 속도를 유지합니다.
- 구간이나 방향을 바꾸려면 `"samples": {"tail": {"builtin": "house.foam", "start": 0.2, "end": 1.5, "reverse": true}}`로 등록하고 `"sample": "tail"`을 씁니다. 하나의 정의에는 `file`과 `builtin` 중 하나만 지정합니다. 이름이 겹치면 악보의 `samples` 정의가 우선합니다.
- `python3 -m synthdive list`의 `sampler_patches`에서 전체 이름, 길이(초), 해당 음색의 기준음과 BPM을 조회할 수 있습니다.

## WAV 샘플러

에이전트에 로컬 WAV 파일의 경로와 원하는 음정·길이 또는 키·BPM을 전달하세요. 아래 예시에서는 Git에서 제외한 `samples/` 폴더를 사용합니다. 다른 폴더의 파일도 경로로 지정할 수 있습니다.

### OpenAI Sound 멀티샘플

[OpenAI Sound와 SynthDive로 게임 음악 만들기](composition/openai-sound.md)에서 칼림바 음색 비교, 하이게인 기타의 옥타브 판별, 마림바 독주를 네 장면의 주제로 편곡한 과정을 확인할 수 있습니다. [오프라인 청취판](composition/openai-sound.html)을 브라우저에서 열면 19개 음원을 비교하며 읽을 수 있습니다.

Sound가 연결된 Codex에 “칼림바 E4를 약·중·강으로 두 번씩 따로 생성해서 SynthDive로 연주해 줘”라고 요청하세요. 에이전트가 강약과 주법을 지정해 Sound에서 각각 다른 연주를 받고, SynthDive가 음정과 음량을 보정해 건반에 배정합니다. 같은 음을 반복하면 같은 강약 구간의 녹음이 돌아가며 재생됩니다. [칼림바, 팜뮤트 기타, 피치카토 첼로 예제와 연동 절차](../examples/sound_layers/README.md)를 참고하세요.

### 루프를 곡의 키와 BPM에 맞추기

```sh
python3 -m synthdive analyze 'samples/loop_120BPM_F#min.wav'
python3 -m synthdive sample 'samples/loop_120BPM_F#min.wav' --key Am --bpm 100 \
  -o output/loop.wav --score-out output/loop.json
python3 -m synthdive render output/loop.json -o output/again.wav
```

위 예시는 F# 단조 루프를 3반음 올려 A 단조로 맞추고, 길이를 120/100배로 늘립니다. 원본 2초는 2.4초가 됩니다.

- `analyze`는 길이, 채널, 샘플레이트, 피크와 평균 제곱근 레벨을 JSON으로 반환합니다. `filename_hints.key`와 `filename_hints.bpm`은 파일명에서 읽은 값입니다. 키와 템포가 빠졌거나 숫자가 여러 개면 `--source-key 'F#min' --source-bpm 120`으로 지정하세요. 명시한 값이 우선합니다.
- `--key`는 가까운 방향으로 전체를 이조합니다. 장조·단조를 서로 바꾸는 기능은 없습니다. 드럼 루프는 `--bpm`만 지정하면 음높이를 유지합니다. BPM 범위는 30~300입니다.
- `--score-out`은 원본 경로와 적용한 설정을 기록합니다. 원본 WAV는 따로 보관하세요. 렌더 결과의 `samples`에 사용한 샘플 정의가 나옵니다. 원본과 같은 경로로 렌더링하면 오류가 납니다.

### 단음 조율과 구간 편집

```sh
python3 -m synthdive analyze samples/pluck.wav
python3 -m synthdive sample samples/pluck.wav --pitch D4 --duration 1.5 -o output/pluck.wav
python3 -m synthdive sample samples/hit.wav --start 0.1 --end 0.6 --reverse --transpose -5 --stretch 2 -o output/hit.wav
python3 -m synthdive sample samples/pad.wav --mode loop --duration 6 -o output/pad.wav
```

- `root_hz`, `root_note`, `detune_cents`는 선택 구간의 단음 추정치입니다. `--pitch D4`는 기본적으로 이 주파수를 기준으로 조율합니다. 안정적인 음을 찾지 못하면 분석값은 `null`입니다. 기준음을 알면 `--root C4` 또는 `--root 261.63`처럼 지정하세요. 화음이나 타격음에는 `--transpose`가 적합합니다.
- `--transpose`는 ±36반음, `--tune-cents`는 ±100센트까지 조절합니다. `--start`, `--end`는 원본 안의 초 단위 위치입니다. 구간을 자른 뒤 `--reverse`를 적용합니다. 모노·스테레오 8~192 kHz의 8/16/24/32비트 정수 PCM WAV를 지원하며 한 구간은 0.005~60초입니다.
- `--duration`은 목표 초 수, `--stretch`는 원본 구간 길이의 배율(0.1~10), `--bpm`은 목표 템포입니다. 셋 중 하나만 사용하세요. 이 옵션들이나 `--key`를 쓰면 기본 모드는 `stretch`이며 그 외에는 `classic`입니다. 큰 배율에서는 소리가 거칠어질 수 있습니다.

| mode | 동작 |
| --- | --- |
| `classic` | 재생 속도로 이조합니다. 한 옥타브 올리면 길이가 절반이 됩니다. 원음이 끝나면 멈춥니다. |
| `stretch` | 이조와 별개로 선택 구간 전체를 목표 길이에 맞춥니다. CLI에서 길이를 생략하면 원본 구간 길이를 유지합니다. |
| `loop` | 이조한 구간을 지정한 길이까지 반복합니다. 반복 주기를 유지하며 경계를 짧게 섞습니다. |

### 악보에서 여러 샘플 사용하기

`samples`에 원본을 각각 등록합니다. JSON 파일의 상대 경로는 악보가 있는 폴더 기준이며, 표준 입력과 Python에서는 작업 폴더 기준입니다. Python의 `render(score, path, base_dir=...)`로 기준 폴더를 지정할 수 있습니다.

```json
{
  "kind": "bgm", "bpm": 100, "length": 4,
  "samples": {
    "beat": {"file": "samples/drums.wav", "mode": "stretch"},
    "hit": {"file": "samples/hit.wav", "root": "C4"}
  },
  "events": [
    {"voice": "sampler", "sample": "beat", "duration": 4, "gain": 0.7},
    {"voice": "sampler", "sample": "hit", "at": 2, "pitch": "D4", "velocity": 90}
  ]
}
```

`file`, `start`, `end`, `reverse`, `root`는 샘플 정의에 둡니다. `mode`, `transpose`, `tune_cents`는 이벤트에서 덮어쓸 수 있습니다. `pitch`를 생략하면 기준음 분석 없이 상대 이조만 적용합니다. `duration`은 BGM에서 박 수, 효과음에서 초입니다. `attack`과 `release`는 초 단위이며 기본값은 각각 0.0004와 0입니다. 파트 레이어에도 `voice`와 `sample`을 지정할 수 있습니다.

### 샘플러로 농현 연주하기

줄을 뜯은 뒤 음높이가 변하는 모양을 `nonghyeon`으로 정합니다. 다음 악보를 프로젝트 루트에 `nonghyeon.json`으로 저장하고 `samples/pluck.wav`에 단음 WAV를 준비하세요.

```json
{
  "kind": "sfx", "length": 4, "room": 0.18, "soft_clip": 1.7,
  "samples": {
    "string": {"file": "samples/pluck.wav", "root": "auto", "pluck_response": true}
  },
  "events": [
    {"voice": "sampler", "sample": "string", "pitch": "D4", "duration": 0.8, "nonghyeon": "light"},
    {"voice": "sampler", "sample": "string", "pitch": "E4", "at": 0.8, "duration": 0.6, "nonghyeon": "push"},
    {"voice": "sampler", "sample": "string", "pitch": "G4", "at": 1.4, "duration": 1.7, "release": 0.4,
     "nonghyeon": {"shape": "sing", "depth": 0.8, "speed": 1.1}}
  ]
}
```

```sh
python3 -m synthdive render nonghyeon.json -o output/nonghyeon.wav
```

| `shape` | 연주 방식 |
| --- | --- |
| `light`, `sing` | 처음 뜯는 소리를 살린 뒤 가볍게 또는 깊게 떱니다. |
| `lean`, `settle` | 살짝 낮게 시작해 떨거나, 떨다가 끝음을 살짝 내립니다. |
| `push`, `rise` | 줄을 눌러 143센트 올렸다가 놓거나, 61센트 아래에서 시작해 목표음으로 올라갑니다. |
| `soft`, `fall` | 소리를 낸 뒤 각각 23센트, 62센트 내립니다. |
| `off` | 농현을 끕니다. 기본값입니다. |

- 이름만 지정하거나 객체로 `shape`와 함께 음높이 변화 폭 `depth`(0~2배), 동작 속도 `speed`(0.25~4배)를 지정합니다. 두 배율은 기본 1이며 `depth`가 0이면 농현을 끕니다. 속도는 음표의 시작 위치와 길이에 영향을 주지 않습니다.
- `pluck_response: true`는 약하게 뜯은 음의 날카로운 소리를 줄이고 줄의 여운을 키웁니다. 기본값은 `false`입니다. `nonghyeon`과 `pluck_response`는 각각 샘플 정의, 파트 레이어, 이벤트 순으로 뒤의 설정이 우선합니다.
- 한 음을 미리 들으려면 `python3 -m synthdive sample samples/pluck.wav --pitch G4 --nonghyeon sing --pluck-response -o output/note.wav`를 실행하세요. `python3 -m synthdive list`의 `sampler_nonghyeon`에 지원하는 이름이 나옵니다.

### 마이크 녹음

```sh
python3 -m synthdive record --seconds 3 -o samples/take.wav
python3 -m synthdive sample samples/take.wav --stretch 1.5 -o output/take.wav
```

마이크 녹음에만 FFmpeg와 마이크 권한이 필요합니다. `record`는 0.05~60초를 음량 보정 없이 48 kHz 모노 16비트 WAV로 저장하고 분석 결과를 반환합니다. 새 출력 경로를 사용하세요. macOS와 Linux에서는 기본 입력을 쓰며 `--device`로 장치를 지정할 수 있습니다. Windows에서는 `--device`로 입력 장치 이름을 지정합니다. 악보를 렌더링할 때 마이크를 켜지 않습니다.

Python에서는 `from synthdive import analyze_sample, sample_score, record_sample, render`로 같은 기능을 사용합니다. 예를 들어 `render(sample_score("samples/take.wav", stretch=1.5), "output/take.wav")`로 길이를 늘립니다.

## 사람이 읽는 악보로 내보내기

악보 JSON을 [GNU LilyPond](https://lilypond.org) 소스로 바꾸고, LilyPond가 설치되어 있으면 PDF까지 만듭니다. 연주자에게 건넬 총보나 편곡을 눈으로 검토할 자료가 필요할 때 씁니다.

```sh
python3 -m synthdive engrave output/trail.json --key Am --title "Trail" -o output/trail.ly
python3 -m synthdive engrave output/trail.json --key Am --title "Trail" -o output/trail.pdf
python3 -m examples.dawn_departure.score
```

- `.ly`는 LilyPond 없이도 만들어집니다. `.pdf`를 지정하면 같은 이름의 `.ly`를 쓴 뒤 `lilypond`를 실행합니다. LilyPond가 없으면 `.ly`만 남기고 오류로 끝납니다. macOS는 `brew install lilypond`, 그 밖에는 [lilypond.org](https://lilypond.org/download.html)에서 설치합니다. LilyPond 2.26.0에서 확인했습니다.
- 믹서는 박자표와 조표 없이 소리를 내므로, 표기에 필요한 정보는 악보의 `notation` 객체나 명령 옵션으로 줍니다. 둘 다 있으면 옵션이 우선합니다. `render`는 `notation`을 무시하므로 같은 JSON으로 WAV와 PDF를 모두 만들 수 있습니다.
- Python에서는 `engrave(score, "score.pdf", key="Bb")`로 파일을 쓰고, `lilypond(score)`로 소스 문자열과 요약을 받습니다.

| notation 필드 | 의미 |
| --- | --- |
| title, subtitle, composer | 첫 쪽 머리글입니다. |
| time | `"6/8"` 같은 박자표입니다. 기본 4/4입니다. 6/8, 9/8, 12/8은 점4분음표 단위로 묶어 적습니다. |
| key | `"Bb"`, `"F#m"` 같은 조입니다. 기본 C입니다. 전조가 있으면 `[[1, "Bb"], [49, "C"]]`처럼 1부터 센 마디 번호와 함께 적습니다. |
| tempo | sfx 악보 전용입니다. 초를 박으로 바꿀 분당 4분음표 수이며 기본 60입니다. 마디마다 달라지면 `[[1, 90], [3, 92]]`처럼 적습니다. bgm은 `bpm`을 씁니다. |
| offset | 첫 마디가 시작하는 위치입니다. 악보와 같은 단위이며 기본 0입니다. |
| grid | 음의 시작과 길이를 반올림하는 격자입니다. 4분음표 기준 1, 0.5, 0.25, 0.125 중 하나이며 기본 0.25(16분음표)입니다. |
| marks | `[[1, "Intro"], [5, "Verse 1"]]`처럼 마디 위에 적을 구간 이름입니다. |
| voices | 이 목록의 voice만 그립니다. |

명령은 `--title`, `--subtitle`, `--composer`, `--time`, `--key`, `--tempo`, `--offset`, `--grid`, `--voices`를 받습니다. 마디별 조와 템포, 구간 이름은 `notation`에만 적을 수 있습니다.

- 보표는 목관, 금관, 타악기, 건반·하프·기타, 합창, 현악기 순으로 놓습니다. 합창은 `_pp`, `_messa`, `_forte` 음색을 성부마다 한 보표에 모으고 모음을 가사 자리에 적습니다. 하프와 건반은 가온 다를 기준으로 큰보표에 나눕니다. 음높이가 없는 타악기와 드럼 키트의 각 `piece`는 한 줄 보표가 됩니다. sampler처럼 한 voice에 음높이가 있는 이벤트와 없는 이벤트가 섞이면 보표를 둘로 나눕니다.
- 모든 악기를 실음으로 적습니다. 호른과 클라리넷도 이조하지 않습니다. 콘트라베이스, 기타, 테너는 옥타브 음자리표를 씁니다.
- 음명으로 쓴 음은 그 임시표를 유지하고, Hz로 쓴 음은 그 마디의 조에 맞춰 올림표나 내림표로 적습니다.
- 같이 시작해 같이 끝나는 음은 화음으로 묶고, 겹치는 선율은 성부를 나눕니다. 하프나 피아노처럼 울림이 남는 악기는 성부를 둘까지만 쓰고 넘치는 음은 다음 음 앞에서 끊어 적습니다.
- velocity는 49, 64, 79, 94, 109를 경계로 pp부터 ff까지 적습니다. 한 음만 큰 경우는 악센트입니다. 스타카토와 스피카토는 점, 트레몰로와 롤은 기둥의 사선, 현악기 피치카토는 pizz.와 arco로 적습니다.
- 박보다 조금 앞서 연주한 음과 숨이나 활을 위해 격자 한 칸 일찍 뗀 긴 음은 적힌 음가로 되돌립니다. 셋잇단음, 꾸밈음, 글리산도, `end_pitch`, 벤딩, 프렛 이동은 적지 않습니다. `choir_breath`와 음높이 없는 하프 글리산도처럼 적을 음이 없는 이벤트는 건너뜁니다.

결과 JSON에는 `ly`, `pdf`, 마디 수 `bars`, 보표 이름 `staves`, 적은 음 수 `notes`, 건너뛴 이벤트 수 `skipped`, 끊어 적은 음 수 `cut_short`, 반올림으로 옮긴 평균 박 수 `mean_shift`가 있습니다. `mean_shift`가 격자의 4분의 1에 가까우면 박자표, 템포, offset이 연주와 맞지 않는 것입니다.

[새벽 출항 예제](../examples/dawn_departure/score.py)는 초 단위 악보에 6/8박자, 마디별 템포, 전조, 구간 이름을 `notation`으로 붙여 관현악과 합창 22보표, 60마디 총보를 `examples/dawn_departure/output/dawn-departure.ly`로 쓰고, LilyPond가 있으면 A4 다섯 쪽짜리 `dawn-departure.pdf`도 만듭니다.

## DAW로 내보내기

악보를 DAW에서 이어서 작업할 수 있게 MIDI 파일, 트랙별 스템, 기준 믹스로 내보냅니다. 어느 DAW에서나 열리는 형식이라 DAW마다 따로 변환할 필요가 없습니다.

```sh
python3 -m synthdive daw output/trail.json -o output/trail-daw --daw ableton
```

`--daw`에는 `ableton`, `logic`, `garageband`, `fl_studio`, `reaper`, `cubase`, `studio_one`, `bitwig`, `pro_tools` 중 하나를 씁니다. 지정하면 결과 JSON의 `import`에 그 DAW에서 불러오는 순서가 들어갑니다. 생략해도 폴더 내용은 같습니다. 이 순서는 각 DAW의 공식 설명서를 따랐고, REAPER는 변경 기록과 튜토리얼을, Pro Tools는 Pro Tools | First 12 도움말을 따랐습니다. 설명서에서 템포나 배치가 그대로 옮겨지는지 확인되지 않은 DAW는 직접 맞추거나 확인하라는 단계가 들어 있습니다. `--no-stems`는 MIDI와 기준 믹스만 쓰고, `--name`은 파일 이름을 정하며, `--cc0-only`는 저작자 표시가 필요한 녹음이 들어 있으면 내보내기를 거절합니다.

폴더에는 다음 파일이 생깁니다.

- **`<이름>.mid`**: 템포와 박자표가 들어 있는 형식 1 MIDI입니다. 트랙은 파트나 악기마다 하나씩이고, 샘플러는 샘플마다 한 트랙입니다. 파트는 레이어 수와 관계없이 적힌 음 그대로 한 번만 들어갑니다. 드럼과 음높이 없는 타악기는 10번 채널의 General MIDI 건반에 놓이고, 나머지 트랙에는 악기에 맞는 General MIDI 프로그램 번호가 붙습니다. 초 단위 악보는 `notation`의 템포와 박자표를 따르며, 없으면 60 BPM으로 써서 1박이 1초가 됩니다.
- **`stems/NN_<트랙>.wav`**: 트랙별 소리입니다. 48kHz, 24비트 스테레오이고 길이와 시작점이 모두 같습니다. 파트 이펙트는 그 트랙의 스템에 들어 있고, `room` 리버브는 `NN_reverb.wav` 한 개에 따로 담깁니다. DAW의 리버브로 바꾸려면 이 스템을 끄면 됩니다. 모든 스템에 같은 게인을 적용하므로 전부 더하면 기준 믹스와 같습니다.
- **`<이름>_mix.wav`**: `render`와 같은 기준 믹스입니다. 16비트로 반올림하면서 일부 샘플이 1단계 다를 수 있습니다. 저작자 표시가 필요하면 `<이름>_mix.credits.txt`가 함께 생깁니다.
- **`export.json`**: 트랙별 음 수, 스템 파일, 프로그램 번호와 채널, 스템 게인이 들어 있습니다.

알아 둘 점은 다음과 같습니다.

- **스템과 MIDI**: 둘을 함께 재생하면 같은 음이 두 번 납니다. 한 트랙을 DAW 악기로 바꿀 때만 그 MIDI 트랙을 켜고 같은 이름의 스템을 끕니다.
- **루프**: `bgm` 악보의 스템과 MIDI 트랙은 길이가 루프 한 바퀴와 같고, 끝을 넘는 잔향은 앞으로 이어져 있습니다. DAW에서 그대로 반복시키면 이어집니다.
- **소프트 클립**: `soft_clip`은 합쳐진 소리에 걸리므로 기준 믹스에만 들어갑니다. 이때 결과에 `soft_clip_on_mix_only`가 표시됩니다.
- **MIDI에 없는 것**: 글라이드, 벤딩, 프렛 이동 같은 주법은 MIDI에 쓰지 않습니다. 음높이 없는 샘플과 노이즈, 생활 녹음은 음표 없이 스템으로만 나가며 결과의 `audio_only`에 나열됩니다.
- **첫 마디 위치**: `notation.offset`이 있으면 첫 마디가 그만큼 뒤에서 시작하고, 결과의 `first_bar_at_beats`가 그 박 수를 알려 줍니다.
- **용량**: 스템은 트랙마다 분당 약 17MB입니다.

에이전트가 이 과정을 명령 한 번으로 처리하고 필요한 내용만 전달하게 하려면 선택형 스킬을 설치합니다. 설치 후 `$export-to-daw`로 호출합니다.

```sh
python3 -m synthdive skill install daw
```

## 에이전트 연동

[선택형 스킬](../AGENTS.md)은 기본 설치에서 비활성 상태입니다. 필요한 연동을 에이전트에게 설치해 달라고 요청하세요. `python3 -m synthdive skill --help`에서 설치와 상태 조회 명령을 확인할 수 있습니다.

작곡을 이어갈 때는 게임 프로젝트에 보관한 [맥락 기록](composition/feedback.md)에서 같은 장면의 최근 결정과 미확인 가설을 먼저 확인합니다. 에이전트가 관리하는 `context.json`과 렌더러에 전달하는 악보 JSON은 별도 파일입니다.

CLI 성공 시 stdout으로 JSON 한 줄을 반환합니다. path, frames, sample_rate, channels, seconds, peak_dbfs, rms_dbfs, boundary_delta, loop를 확인하세요. boundary_delta는 채널별 첫 샘플과 마지막 샘플 차이의 절댓값 중 최댓값입니다. 단독으로 클릭 발생을 판정할 수는 없습니다. 렌더링 실패 시 종료 코드 1과 stderr의 JSON 오류를 확인하세요. 명령행 인자 오류는 종료 코드 2와 사용법을 반환합니다.

프리셋을 JSON으로 저장한 뒤 원하는 이벤트만 수정하거나 직접 작성한 악보를 표준 입력으로 전달할 수 있습니다.

```sh
python3 -m synthdive render - -o output/spark.wav <<'JSON'
{
  "kind": "sfx", "length": 0.5, "seed": 42, "peak_db": -3,
  "events": [
    {"voice":"triangle", "pitch":320, "end_pitch":960, "duration":0.12},
    {"voice":"bell", "at":0.08, "pitch":"E6", "duration":0.42, "gain":0.45, "pan":0.2}
  ]
}
JSON
```

Python에서 프리셋을 편집하는 예입니다.

```python
from synthdive import preset, render

score = preset("pursuit", seed=17, bpm=126, bars=8)
for event in score["events"]:
    if event["voice"] == "hat":
        event["gain"] *= 0.5
print(render(score, "output/chase.wav"))
```

## 악보 규칙

| 필드 | 의미 |
| --- | --- |
| kind, length | sfx는 초, bgm은 4분음표 박 수로 길이를 지정합니다. 총 0.01~120초, length 자체는 0.01~600입니다. |
| bpm | bgm에서 필수이며 30~300입니다. |
| seed | 0~4294967295 정수입니다. 기본 0이며 프리셋 변주와 노이즈에 사용합니다. |
| peak_db | 전체 믹스의 샘플 피크 목표값입니다. 기본 -1, 범위 -60~0 dBFS입니다. |
| soft_clip | 잔향까지 합친 전체 믹스에 `tanh(신호 × soft_clip)`을 적용한 뒤 `peak_db`에 맞춥니다. 값이 클수록 큰 소리의 피크를 부드럽게 누릅니다. 범위는 0~4이며 기본값 0에서는 처리를 건너뜁니다. |
| notation | [악보 내보내기](#사람이-읽는-악보로-내보내기)에 쓰는 박자표, 조, 템포 표입니다. 소리에는 영향이 없습니다. |
| events | 1~4096개의 이벤트 배열입니다. 릴리스를 포함해 모든 이벤트의 길이를 합쳐 최대 1800초입니다. |

각 이벤트에 voice 또는 [part](#파트-프리셋)와 duration이 필요합니다. 일렉기타의 고스트 노트, 드럼 키트, classic 모드의 sampler 등은 duration을 생략할 수 있습니다. 같은 at 값으로 여러 음을 겹쳐 화음이나 복합 효과음을 만듭니다.

| 필드 | 의미 |
| --- | --- |
| at, duration | 프로젝트와 같은 단위입니다. 시작 위치는 기본 0, 길이는 0.001 이상이며 프로젝트 길이 이하입니다. sfx는 끝을 넘길 수 없고 bgm은 남은 음을 앞에 합산합니다. |
| voice | [보컬찹과 콰이어](#edm과-퓨처베이스의-보컬찹과-콰이어)는 녹음과 합성 음색이 있습니다. sine, triangle, bell, pluck, pad, bass는 음정이 있는 소리입니다. noise는 잡음, kick, hat, snare는 고정 음색 드럼입니다. |
| pitch, end_pitch | 음정은 15~8000 Hz 또는 A4, F#3, Bb2 같은 음명입니다. 기본 440 Hz이며 end_pitch를 지정하면 지수 곡선으로 이동합니다. noise는 pitch로 밝기를 조절하며 드럼은 음정 설정을 무시합니다. |
| attack | 소리가 커지는 시간이며 박자와 무관하게 초 단위입니다. 기본 0.002초, 최대 10초이며 음 길이의 절반 이내로 제한됩니다. |
| gain, pan | 상대 음량은 0~4(기본 1), 좌우 위치는 -1~1(기본 0)입니다. 전체 음량은 peak_db로 바꿉니다. |

같은 실행 환경에서 악보와 시드를 고정하면 같은 PCM을 얻습니다. 이미 저장된 악보의 `seed`를 바꿔도 음표는 그대로 유지됩니다. 프리셋을 다시 만들 때도 `nocturne`과 `grove`처럼 연주 타이밍과 세기만 달라지는 곡이 있습니다. [시드별 초안 비교 예제](../examples/sketch/README.md)는 `bgm sketch`의 동작을 보여 줍니다.

## 라이선스

- **코드와 문서**: [MIT 라이선스](../LICENSE)를 따릅니다. 저작권 고지와 라이선스 문구를 유지하면 상업적 목적을 포함해 자유롭게 사용, 수정, 재배포할 수 있습니다.
- **결과물**: 렌더한 WAV와 직접 쓰거나 고친 악보에는 SynthDive가 권리를 주장하지 않습니다. 게임에 넣어 자유롭게 배포할 수 있습니다.
- **내장 음원**: `synthdive/banks`의 녹음은 MIT 라이선스의 대상이 아니며 원저작자의 라이선스(CC0, CC BY)를 따릅니다. 표기가 필요한 경우는 [음원 라이선스와 크레딧](#음원-라이선스와-크레딧)을 참고하세요.
