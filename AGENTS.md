# 선택형 스킬 설치

사용자가 Splice 연동 스킬을 설치하거나 활성화해 달라고 요청하면 저장소 루트에서 `python3 -m synthdive skill install splice`를 실행한다. `python3 -m synthdive skill status splice`로 설치 여부만 확인할 수 있다. 기존 스킬과 충돌하면 그 파일을 보존하고 사용자에게 알린다.

처음 설치하거나 일반 WAV를 처리할 때는 스킬을 설치하지 않는다. 설치 요청만 받은 경우에는 프로젝트 등록부 초기화, 계정 접속, 크레딧 사용을 하지 않는다. 설치가 끝나면 다음 턴에서 `$manage-splice-sounds`로 호출할 수 있다고 안내한다.

# SynthDive로 게임 음악과 효과음을 만들거나 수정할 때

- [프로젝트별 오디오 가이드](docs/composition/project-audio.md)를 참고하고, 대상 게임에 `audio-context.json`이 있으면 기존 음원과 결정의 적용 범위를 확인한다. 다른 게임의 기록이나 청취 실험을 새 프로젝트의 기본값으로 가져오지 않는다.
- [작곡 가이드](docs/composition/README.md)를 읽고, 대상 게임의 기존 악보와 해당 장면의 `context.json`을 찾는다. [장면별 관습](docs/composition/scenes.md)은 맥락이 비었을 때의 출발점으로 쓴다.
- [피드백 절차](docs/composition/feedback.md)에 따라 시안과 변경 근거를 악보 옆에 기록한다. 답변이 없으면 미결로 남긴다. 새 피드백을 받으면 해당 버전을 바탕으로 수정하고 다음 작업에 적용할 범위를 갱신한다.
- 사용자가 결과물이나 보관 위치를 지정했다면 그 요청을 따른다. 문서의 가상 예시는 사용자 선호로 가져오지 않는다.
