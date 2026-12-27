# Splice Sounds 작업 흐름

1. `cue-sheet.md`에 용도별 ID를 정하고 `splice-shortlist.md`에 후보와 확인된 비용을 적습니다.
2. 구매나 크레딧 사용에는 대상과 총비용에 대한 사용자 승인이 필요합니다.
3. `manage-splice-sounds` 스킬의 `register`로 원본과 증명서를 등록합니다. 원본과 PDF는 Git에서 제외한 `.audio-work/`에 보관합니다.
4. `resolve`로 ID 또는 별칭을 조회하고 해시를 확인한 뒤 SynthDive 악보에 원본 ID를 유지합니다.
5. `audit`으로 메타데이터를 검사하고, 증빙을 보관한 기기에서 `audit --require-local`을 실행합니다.

`source-register.md`는 `.splice-sounds.json`에서 생성됩니다. 개인 정보나 계정 정보는 기록하지 않습니다.
