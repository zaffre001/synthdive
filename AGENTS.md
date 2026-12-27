# 선택형 스킬 설치

사용자가 Splice 연동 스킬을 설치하거나 활성화해 달라고 요청하면 저장소 루트에서 `python3 -m synthdive skill install splice`를 실행한다. `python3 -m synthdive skill status splice`로 설치 여부만 확인할 수 있다. 기존 스킬과 충돌하면 그 파일을 보존하고 사용자에게 알린다.

처음 설치하거나 일반 WAV를 처리할 때는 스킬을 설치하지 않는다. 설치 요청만 받은 경우에는 프로젝트 등록부 초기화, 계정 접속, 크레딧 사용을 하지 않는다. 설치가 끝나면 다음 턴에서 `$manage-splice-sounds`로 호출할 수 있다고 안내한다.
