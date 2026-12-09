# AI프롬 시험 문제은행 (AI프롬프트활용능력과 문해력)

- `bank.json` 문제은행 (출제된 문제 누적, `page`는 합본 PDF 쪽수)
- `progress.json` 회차별 출제·오답 기록
- 회차당 20문항 (현재 1~3회차, 총 60문항). AI 내용만 출제: 철학(중국어 방 등)·CLASS101 경영 사례는 제외
- `roundNN_quiz.md` / `roundNN_answers.md` 문제 / 정답·해설
- 시험범위: `../자료/AI프롬_합본_2-3-5-6-8-9-10-11-12-13-14주차.pdf` (1·4·7주차 자료 없음)

## 다음 회차 규칙
1. 풀고 나서 **틀린 번호**를 알려주면 `progress.json`에 기록
2. 다음 20문제 = 지난 오답 전부 + 한 번도 안 나온 새 문제 (정답 맞힌 문제는 제외)
3. 새 문제는 슬라이드의 CAP·핵심 메시지·Takeaway·빨간 강조 부분을 우선 출제 (★ = priority 2)

## 퀴즈 앱
- 앱: https://claude.ai/artifact/W4i3Dm3ddeRe7eidKSYpwG (`quiz.html`, 드론 퀴즈와 같은 형식). 문제는 앱 DB `rounds/roundNN`, 결과(오답 id)는 `attempts/roundNN`에 저장
