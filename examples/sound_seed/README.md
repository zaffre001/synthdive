[English](README.en.md) · **한국어**

# 언덕 위 간이역

[Sound 실험 가이드](../../docs/composition/openai-sound.md)에서 같은 주제를 마을·필드·일반 전투·보스전에 적용한 예를 볼 수 있다.

OpenAI Sound가 만든 마림바 독주에서 연주 시점과 음높이를 뽑아 다른 악기로 주제를 이어가는 실험이다. [네 마디 악보](motif.json)만으로 두 편곡을 다시 만들 수 있다. 원음은 합주에 섞지 않는다.

## 연주하기

SynthDive 저장소 루트에서 실행한다.

```sh
python3 -m examples.sound_seed.station
```

`output/sound-seed/`에 주제(motif), 첫차(day), 막차(night)의 JSON 악보와 WAV가 생긴다. 완성곡은 파일 전체가 한 바퀴다. 연주를 바꾸려면 해당 JSON을 복사해 고친 뒤 `python3 -m synthdive render 수정본.json -o 수정본.wav`로 렌더한다.

| 마디 | 아침 96 BPM | 밤 80 BPM | 선율 |
| --- | --- | --- | --- |
| 1~4 | 0초, 마림바 | 0초, 피아노 | 원음의 13개 음과 시작 박을 유지 |
| 5~8 | 10초, 클라리넷 | 12초, 하프 | 같은 리듬을 D장조 음계에서 3도 위로 이동 |
| 9~12 | 20초, 플루트와 피아노 | 24초, 클라리넷 | 반복음과 도약을 발전시켜 새로 쓴 구절 |
| 13~16 | 30초, 마림바 | 36초, 피아노 | 첫 주제를 한 옥타브 높여 재현 |

## 직접 생성한 시안에서 선율 추출하기

실험에서는 Sound에 해 뜰 무렵의 간이역을 묘사한 D장조, 4/4박자, 96 BPM의 마림바 독주를 요청했다. 리듬과 구체적인 음은 맡겼다. 첫 박에 바로 시작하고, 반주와 잔향이 적고, 음마다 타격이 분리된 10초 WAV가 적합하다.

```sh
python3 -m examples.sound_seed.extract output/sound-seed/originals/idea.wav --bpm 96 --bars 4 -o output/sound-seed/sketch.json
python3 -m synthdive render output/sound-seed/sketch.json -o output/sound-seed/sketch.wav
python3 -m examples.sound_seed.station --motif output/sound-seed/sketch.json --output output/sound-seed/variation
```

첫 명령은 각 타격 전후 30 ms의 음량 차이로 시작점을 찾고, 이어지는 울림에서 가장 강한 주파수를 측정한다. 시작점을 8분음표 간격으로 맞추고 다음 음까지의 간격과 세기로 길이와 강약을 추정한다. 표준 출력에 원래 시각과 주파수가 나온다. 이번 시안은 9.97초에 다음 마디로 넘어가는 짧은 타격이 있어 네 마디 바깥으로 처리했다.

BPM과 마디 수는 입력값이다. 이 방식은 화음, 배음이 강한 악기, 레가토, 자유로운 템포의 연주에서 음을 놓치거나 다른 음으로 읽을 수 있다. 사용 전에 원음과 추출본을 비교한다. 이 편곡은 C♯4~B4 음역 안의 D장조 네 마디에 맞춰 화성, 중간부와 악기 배치를 직접 작성했다. 다른 선율을 쓰면 화성과 응답 구절도 검토한다.

[실험 기록](context.json) · [추출 코드](extract.py) · [편곡 코드](station.py)
