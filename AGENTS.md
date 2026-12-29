[English](AGENTS.en.md) · **한국어**

# 선택형 스킬 설치

사용자가 Splice 연동 스킬을 설치하거나 활성화해 달라고 요청하면 저장소 루트에서 `python3 -m synthdive skill install splice`를 실행한다. `python3 -m synthdive skill status splice`로 설치 여부만 확인할 수 있다. 기존 스킬과 충돌하면 그 파일을 보존하고 사용자에게 알린다.

처음 설치하거나 일반 WAV를 처리할 때는 스킬을 설치하지 않는다. 설치 요청만 받은 경우에는 프로젝트 등록부 초기화, 계정 접속, 크레딧 사용을 하지 않는다. 설치가 끝나면 다음 턴에서 `$manage-splice-sounds`로 호출할 수 있다고 안내한다.

사용자가 DAW 내보내기 스킬을 설치해 달라고 요청하면 `python3 -m synthdive skill install daw`를 실행하고, 다음 턴에서 `$export-to-daw`로 호출할 수 있다고 안내한다. 설치 요청만 받은 경우에는 악보를 내보내지 않는다.

# DAW로 옮겨 달라는 요청을 받았을 때

`python3 -m synthdive daw <악보.json> -o <폴더> --daw <DAW>` 한 번으로 MIDI, 트랙별 스템, 기준 믹스를 쓴다. 음표를 옮겨 적거나 변환 코드를 새로 쓰지 않는다. 스킬을 설치하지 않아도 이 명령은 쓸 수 있다. 결과 JSON의 `import` 단계와 [알아 둘 점](docs/reference.md#daw로-내보내기)을 사용자에게 전한다.

# OpenAI Sound 연동 작업을 할 때

작업을 시작하기 전에 [OpenAI Sound와 SynthDive로 게임 음악 만들기](docs/composition/openai-sound.md)를 먼저 읽는다. 단음 생성, 샘플 선별과 보정, 선율 추출, 장면별 편곡 중 해당 작업에 필요한 절차와 검수 요령을 참고한다.

## 멀티샘플을 요청받았을 때

- [Sound 연동 예제](examples/sound_layers/README.md)를 참고한다. 벨로시티 레이어, 라운드 로빈, 특수 주법은 Sound에서 각각 새 연주를 생성한다. 로컬 WAV 작업이나 내장 악기 연주에는 이 단계를 생략한다.
- 새 출력 폴더에 `python3 -m synthdive sound plan`으로 계획을 만든다. `audiogen:generate-audio` 스킬에 따라 `takes`의 각 `request`를 Sound의 `generate_audio` 도구에 한 번씩 전달한다. 응답마다 해당 `file`에 원음을 저장하고 스킬의 저장·검수·복구 절차를 따른다. 실패한 테이크를 복제나 합성으로 채우지 않는다.
- `python3 -m synthdive sound build`로 실측 음정, 음색, 배정 구간과 채택 수를 확인하고 `render`로 연주를 검증한다. 자동 감지와 다른 수동 보정 및 부족한 테이크는 결과에 명시한다.

# SynthDive로 게임 음악과 효과음을 만들거나 수정할 때

- [프로젝트별 오디오 가이드](docs/composition/project-audio.md)를 참고하고, 대상 게임에 `audio-context.json`이 있으면 기존 음원과 결정의 적용 범위를 확인한다. 다른 게임의 기록이나 청취 실험을 새 프로젝트의 기본값으로 가져오지 않는다.
- [작곡 가이드](docs/composition/README.md)를 읽고, 대상 게임의 기존 악보와 해당 장면의 `context.json`을 찾는다. [장면별 관습](docs/composition/scenes.md)은 맥락이 비었을 때의 출발점으로 쓴다.
- 새 곡이나 루프를 의뢰받으면 [선율과 코드 진행 직접 쓰기](docs/composition/melody.md)에 따라 에이전트가 동기와 쉼, 베이스, 화음의 실제 음과 교체 시점을 악보에 직접 쓴다. 지정된 선율·진행·작업 방식이 우선이다. 프리셋과 시드 탐색은 선택 사항이며 후보 수나 차이로 완성도를 판단하지 않는다.
- 독립된 곡이나 루프를 여러 개 쓸 때는 분위기와 악기 구성이 같아도 [박자·템포·곡 구조를 곡마다 다르게 설계한다](docs/composition/melody.md#forms). 사용자가 지정한 조건과 게임의 동기화 요건은 지킨다. 첫 구절의 강세와 한 바퀴의 전개가 귀로 구별되는지 확인한다.
- 한 곡을 다듬을 때는 편곡 전에 핵심 구절을 얇은 편성으로 확인한다. 선율이나 화성 중 한쪽을 유지해 다른 쪽을 퇴고하고, 어느 마디에서 무엇이 들리게 됐는지 기록한다. 의도한 반복과 장면에 필요한 여백을 지킨다.
- [피드백 절차](docs/composition/feedback.md)에 따라 시안과 변경 근거를 악보 옆에 기록한다. 답변이 없으면 미결로 남긴다. 새 피드백을 받으면 해당 버전을 바탕으로 수정하고 다음 작업에 적용할 범위를 갱신한다.
- 사용자가 결과물이나 보관 위치를 지정했다면 그 요청을 따른다. 문서의 가상 예시는 사용자 선호로 가져오지 않는다.

# 렌더링 코드나 예제의 마스터링을 고칠 때

- [렌더링 속도 가이드](docs/rendering-speed.md)를 먼저 읽는다. 필터와 마스터링은 `np.fft`로 직접 짜지 않고 `synthdive.audio.equalize`를 쓴다. 루프 길이에 큰 소수가 섞이면 전체 FFT가 몇 배 느려진다.
- 스레드 수가 달라도 결과가 같아야 한다. 라운드 로빈과 난수처럼 순서에 따라 달라지는 값은 음표를 스레드에 넘기기 전에 악보 순서대로 정한다.
- 고친 뒤 이전 코드의 WAV와 비교하고, 달라진 샘플의 비율과 최대 차이를 사용자에게 알린다.
