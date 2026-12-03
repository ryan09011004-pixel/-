# 박상욱 항공기설계 문제은행

- `bank.json` 문제은행 (출제된 문제 누적, 정답 번호는 1~4)
- `progress.json` 회차별 출제·오답 기록
- `roundNN_quiz.md` / `roundNN_answers.md` 문제 / 정답·해설
- 범위: 항공기 도면 이론(빨간 테두리) + CAD 명령어. 상세 정리는 `../시험범위_정리.md`

## priority
0 = 필기·형광펜·파란글씨가 겹친 빨간박스, 1 = 빨간박스, 2 = CAD 자료

## 다음 회차 규칙
1. 풀고 나서 **틀린 번호**를 알려주면 `progress.json`에 기록
2. 다음 30문제 = 지난 오답 전부 + 한 번도 안 나온 새 문제 (맞힌 문제는 제외)
3. 새 문제는 빨간 박스·필기·파란 글씨 우선, CAD는 명령어 위주

## 퀴즈 앱
- 앱: https://claude.ai/artifact/DCSUukZZYugDrZWUi7z8gm (`quiz.html`)
- 문제는 파일 안에 들어 있고, 풀이 기록(오답)은 열어 본 브라우저에만 저장됨
- 결과 화면의 "틀린 번호"를 Claude에게 알려주면 `progress.json`에 기록하고 다음 회차를 만듦
- 새 회차 추가: `bank.json`에 문제를 더하고 `quiz.html`의 `ROUNDS`에 회차를 추가한 뒤 재게시
