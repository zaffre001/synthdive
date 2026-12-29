[English](README.en.md) · **한국어**

# OpenAI Sound로 악기 샘플 만들기

[실험에서 배운 샘플 선별과 연주 요령](../../docs/composition/openai-sound.md)에서 칼림바의 강약별 측정값과 기타의 옥타브 오류를 확인할 수 있다.

Sound를 사용할 수 있는 Codex에서 다음과 같이 요청한다.

> guitar.json을 사용해 OpenAI Sound로 하이게인 기타 샘플을 생성하고, 같은 음을 일반 피킹과 팜뮤트로 번갈아 연주해 줘.

| 설정 파일 | Sound에 요청할 연주 | 호출 수 |
| --- | --- | ---: |
| [kalimba.json](kalimba.json) | E4 한 음을 약·중·강으로 각각 두 번 | 6 |
| [guitar.json](guitar.json) | D3 일반 피킹과 팜뮤트를 각각 두 번 | 4 |
| [cello.json](cello.json) | A3 활 연주와 피치카토를 각각 두 번 | 4 |

## 생성과 저장

1. 에이전트가 설정을 읽고 새 폴더에서 요청 목록을 만든다.

   ```sh
   python3 -m synthdive sound plan examples/sound_layers/kalimba.json -o output/kalimba/plan.json
   ```

2. 에이전트가 Sound 플러그인으로 각 테이크를 생성한다. 위 명령은 오프라인에서 JSON을 준비하는 단계다. 터미널에서 단독으로 실행해도 Sound에 접속하지 않는다.

   - `notes` × `articulations` × `dynamics` × `round_robin`이 호출 수다. 예제의 `notes`를 `["C4", "E4", "G4"]`로 바꾸면 총 18회다. `seconds`는 테이크당 길이로 0.1~60초까지 0.1초 단위로 지정한다.
   - 강약은 `soft`, `medium`, `hard`로 나눠 연주 동작과 어택을 다르게 요청한다. 주법은 `normal`, `pluck`, `pick`, `palm_mute`, `arco`, `pizzicato` 중 선택한다. 직접 지시하려면 `"articulations": {"snap": "snap pizzicato, pull the string against the fingerboard"}`처럼 쓴다.
   - 에이전트는 새로 만든 계획의 `takes`를 순서대로 읽는다. 각 항목의 `request` 객체 전체를 Sound의 `generate_audio` 인자로 사용한다. `caption`, `seconds`, `seed`가 들어 있다. 같은 음의 반복은 연주 지시를 유지하고 시드를 바꾼다.
   - 스킬의 절차에 따라 각 결과를 확인하고 계획 파일 기준 `file` 경로에 WAV를 저장한다. 녹음을 들어 보며 여러 번 울리는 소리와 무음을 확인한다. 이미 받은 녹음을 덮어쓰지 않는다. 파일이 빠지면 다음 단계에서 경로를 알려 준다.

3. SynthDive가 로컬 파일을 분석하고 미리듣기 악보를 만든다. 생성한 원음은 그대로 남는다.

   ```sh
   python3 -m synthdive sound build output/kalimba/plan.json -o output/kalimba/score.json > output/kalimba/report.json
   python3 -m synthdive render output/kalimba/score.json -o output/kalimba/preview.wav
   ```

## 검수와 연주

- 보고서의 `takes`에는 실측 `detected_hz`, 재생 기준 `root_hz`, 가장 가까운 음 `root_note`와 편차 `detune_cents`가 있다. `note`는 요청했던 음이다. 실측값이 다르면 같은 주법·강약 안에서 실측한 건반을 기준으로 배정한다. 인접 기준음의 중간에서 구간을 나누며 양 끝은 C0, B8까지 확장한다. 멀리 이조하면 어택과 길이도 달라지므로 실제 연주 음역에 가까운 음을 확보한다.
- `partials`에는 비배음 성분에 이어 기본음과 2~8배음의 에너지 비율이 실린다. `attack_ms`는 시작부터 피크 전력의 80%까지, `decay_ms`는 그 지점부터 피크 대비 20 dB 떨어질 때까지다. 구간 끝까지 떨어지지 않으면 `decay_censored`가 참이다. 같은 주법·강약에 유효한 샘플이 3개 이상이면 배음과 두 시간을 중앙값과 비교해 `distance`가 `limit`보다 큰 음을 제외한다. 무음, 불안정한 음정, 중복 파형도 `reject`에서 확인한다.
- 발음 초반 최대 250 ms의 RMS를 기준으로 샘플별 `gain_db`를 계산한다. 목표는 −24 dBFS이고 보정 폭은 ±24 dB다. 실제 연주에서는 벨로시티에 따라 다시 강약이 생긴다.
- `zones`에 채택된 테이크 수와 범위가 나온다. 세 레이어가 모두 있으면 벨로시티 1~60, 61~96, 97~127을 쓴다. 없는 강약은 가까운 레이어가 담당한다. 두 개 이상 남은 건반은 악보의 `round_robin` 목록을 시간순으로 순환한다. 다른 음정·강약·주법을 연주해도 해당 순서는 유지된다. 매 렌더링은 첫 테이크부터 시작한다.
- 미리듣기 악보는 최대 120개 음을 재생한다. `parts`와 `samples`를 유지하고 `events`를 바꿔 연주한다. 예를 들어 첼로의 주법 전환은 다음과 같다.

```json
[
  {"at": 0, "part": "arco", "pitch": "A3", "velocity": 80, "duration": 1.2, "release": 0.15},
  {"at": 1.5, "part": "pizzicato", "pitch": "A3", "velocity": 80}
]
```

이미 녹음한 WAV도 `{"takes":[{"file":"a.wav","articulation":"pick","dynamic":"medium"}]}` 형식으로 바로 빌드할 수 있다. 한 파일의 여러 연주는 테이크마다 초 단위 `start`, `end`를 지정한다. 왜곡된 기타처럼 옥타브 추정이 모호하면 별도로 확인한 주파수를 `root`에 적는다. 보정한 계획을 다른 이름으로 저장한 뒤 `sound build`를 다시 실행하면 원래 추정치와 보정값이 모두 기록된다.
