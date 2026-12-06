# 심재동 시험 문제은행 (통신·항법·자동비행)

- `bank.json` 문제은행 (출제된 문제 누적, 정답은 1부터 시작하는 보기 번호)
- `progress.json` 회차별 출제·오답 기록 (1회차 20문항; 나머지 10문항은 다음 회차용으로 bank.json에 보관)
- `roundNN_quiz.md` / `roundNN_answers.md` 문제 / 정답·해설

## 규칙
1. 풀고 나서 **틀린 번호**를 알려주면 `progress.json`에 기록
2. 다음 30문제 = 지난 오답 전부 + 한 번도 안 나온 새 문제
3. 새 문제는 정리노트의 **노란 형광펜** 부분(및 PDF의 파란 글씨·빨간 박스·별표)을 우선 출제

## 퀴즈 앱
- 앱: https://claude.ai/artifact/FLPzGn5CpFFgXsitLqpMdk (`quiz.html`, 드론 퀴즈 앱과 같은 형식)
- 문제는 앱 DB `rounds/roundNN`, 결과(오답 id)는 `attempts/roundNN`에 저장됨
- 다음 회차: `attempts`의 `wrongIds` 전부 + 안 나온 새 문제 → 새 `rounds/roundNN` 문서로 추가 (앱 재배포 불필요)
