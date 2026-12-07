---
name: trend-finder
description: 키 없이 yt-dlp만으로 분야(카테고리)별 인기 쇼츠/영상을 찾고, 구독자 대비 조회수가 높은 '아웃라이어'를 골라 표로 정리한다. "인기 영상 찾아줘", "요즘 뜨는 쇼츠", "분야별 트렌드", "조회수 터진 영상", "레퍼런스 영상 찾기", "trending", "outlier" 요청에 사용한다. 찾은 영상은 watch/video-content-analyzer로 분석하고 video-caption/claude-shorts로 편집한다.
---
# trend-finder (키 불필요)
## 사용
`python3 .claude/skills/trend-finder/scripts/find.py "검색어" [--shorts] [--cc] [--days 30] [--n 30] [--min-views 100000] [--region KR --lang ko]`
- **서버/클라우드에서는 환경변수 `YOUTUBE_API_KEY`(YouTube Data API v3, 무료 키) 설정 시 공식 API로 동작**(봇 차단 없음). 키가 없으면 yt-dlp로 시도(로컬 PC 권장).
- `--cc`: Creative Commons(CC BY, 재사용 허용) 영상만. 출처 표기 필수, 영상 속 제3자 저작물(음악·방송 클립)은 별개.
- 검색어 예: "코미디 쇼츠", "요리 레시피", "운동 루틴", "여행 vlog", "재테크"
- 결과: 조회수·길이·채널·업로드일·조회수/일(velocity)·링크, velocity 순 정렬 + CSV(`trend_<검색어>.csv`)
- 분야별 반복 실행: 분야 목록을 돌려 각각 상위 10개를 비교한다.
## 주의
- API 키가 없고 yt-dlp가 봇 차단되면 실패한다. `YOUTUBE_API_KEY`를 쓰거나 로컬에서 `--cookies chrome`을 붙인다. (API는 검색·통계용이며, 영상 다운로드는 API로 불가)
- 조회수만 보지 말고 `x_subs`(조회수/구독자 배수)가 큰 영상이 아웃라이어다.
- 다운로드는 본인 소유/라이선스 영상 또는 분석(학습) 목적에 한정한다. 남의 영상을 그대로 올리면 저작권·재사용 콘텐츠 정책 문제가 생긴다. 편집해 올릴 땐 원작자 허락/라이선스를 확인한다.

## 쇼츠 만들기: make_short.py
`python3 .claude/skills/trend-finder/scripts/make_short.py --url URL --len 30 --title1 "..." --title2 "..." --credit "출처: 채널명(CC BY)" [--subs 자막.srt] --out short.mp4`
- `--url`이면 yt-dlp의 heatmap(가장 많이 다시 본 구간) 피크 주변을 잘라 9:16(블러 배경 + 위 제목 2줄 + 아래 출처)로 만든다. YouTube에 접속 가능한 PC에서 실행. 로컬 파일은 `--file 영상.mp4 --start 초`.
- 자막은 video-caption 스킬로 .srt를 만든 뒤 `--subs`로 입힌다.
