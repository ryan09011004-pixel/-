# 드론 시험 문제은행 (항공기상)

- `bank.json` 문제은행 (출제된 문제 누적)
- `progress.json` 회차별 출제·오답 기록
- `roundNN_quiz.md` / `roundNN_answers.md` 문제 / 정답·해설

## 다음 회차 규칙
1. 풀고 나서 **틀린 번호**를 알려주면 `progress.json`에 기록
2. 다음 20문제 = 지난 오답 전부 + 한 번도 안 나온 새 문제 (정답 맞힌 문제는 제외). 20문제 중 중요 표시 부분 12 : 그 외 8 비율
3. 새 문제는 PDF에서 파란 글씨·빨간 박스·별표 부분을 우선 출제

## 퀴즈 앱
- 앱: https://claude.ai/artifact/DAtkd6pWJtacQikLvmeraA (`quiz.html`, 항상 이 형식으로 출제)
- 문제는 앱 DB `rounds/roundNN`, 결과(오답 id)는 `attempts/roundNN`에 저장됨
- 다음 회차: `attempts`의 `wrongIds` 전부 + 안 나온 새 문제 → 새 `rounds/roundNN` 문서로 추가 (앱 재배포 불필요)
