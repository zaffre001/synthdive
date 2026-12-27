# 등록부와 개인 보관 폴더

`.splice-sounds.json`의 `schema_version`은 1이다. `project_name`, `source_id_prefix`, `paths`, `sources`를 유지한다. `paths`의 프로젝트 상대 경로에는 상위 폴더 이동이나 심볼릭 링크를 쓰지 않는다.

- `work_root`의 기본값은 `.audio-work`이다. 그 아래의 `source_dir`, `license_dir`, `sessions_dir`, `candidates_dir`, `masters_dir`는 개별 프로젝트 설정을 따른다.
- 프로젝트 루트 기준 `cue_sheet`, `shortlist`, `project_workflow`, `source_register`는 공개 가능한 문서다. 생성된 등록부는 직접 수정하지 않는다. 이관 후 `render-register`로 다시 생성한다.
- 각 원본에 고유 `id`와 선택적 `alias`, `provider`, `source_url`, `original_filename`, `acquired_on`, `credits`, `license_pdf_ref`, `sha256`, `used_by`, `notes`를 기록한다. `credits`가 `null`이면 비용 미확인으로 합계에서 제외한다. 증명서 대기 중에는 `license_pdf_ref`가 `null`이다.
- 기존 원본의 ID, 파일명, 취득일, 공개 URL, 해시, 용도 ID 목록과 증명서 연결을 유지한다. ID 형식은 `splice_0001`과 같다. 동일한 파일을 여러 용도로 쓸 때는 `used_by`에 용도 ID들을 기록한다.

```sh
python3 "$TOOL" --project-root "$ROOT" attach-license --id splice_0001 --license-pdf "$PDF"
python3 "$TOOL" --project-root "$ROOT" render-register
python3 "$TOOL" --project-root "$ROOT" audit --require-local
```

일반 감사에서는 개인 파일이 없는 기기에 경고만 남긴다. 로컬 감사에서는 누락된 개인 파일과 미첨부 증명서도 오류로 보고한다. 원본 해시 불일치, 중복 ID, Git에 포함된 비공개 파일은 두 모드 모두에서 오류다.
