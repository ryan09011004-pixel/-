# 작업 규칙

## 컨텍스트 압축
- 컨텍스트가 85%를 넘으면 자동 압축(설정: `.claude/settings.json`의 `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE`).
- 압축은 작업 사이(턴이 끝난 뒤)에 하고, 진행 중인 도구 호출이나 파일 작업은 끊지 않는다.
- 압축 요약은 컨텍스트의 40% 이하가 되도록 짧게 쓴다. 대화 전문, 도구 출력, PDF 내용은 빼고 아래만 남긴다:
  - 현재 하던 작업과 다음 할 일
  - 파일 경로, 퀴즈 앱 링크(https://claude.ai/artifact/DAtkd6pWJtacQikLvmeraA), 브랜치 이름
  - 사용자가 정한 규칙(퀴즈 앱 형식 출제, 오답 포함 30문항, 중요 표시 우선 출제)
- 문제은행과 오답 기록은 파일(`bank.json`, `progress.json`)과 앱 DB에 있으므로 요약에 복사하지 않는다.
