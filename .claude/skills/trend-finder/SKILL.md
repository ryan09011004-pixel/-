---
name: trend-finder
description: 키 없이 yt-dlp만으로 분야(카테고리)별 인기 쇼츠/영상을 찾고, 구독자 대비 조회수가 높은 '아웃라이어'를 골라 표로 정리한다. "인기 영상 찾아줘", "요즘 뜨는 쇼츠", "분야별 트렌드", "조회수 터진 영상", "레퍼런스 영상 찾기", "trending", "outlier" 요청에 사용한다. 찾은 영상은 watch/video-content-analyzer로 분석하고 video-caption/claude-shorts로 편집한다.
---
# trend-finder (키 불필요)
## 사용
`python3 .claude/skills/trend-finder/scripts/find.py "검색어" [--shorts] [--days 30] [--n 30] [--min-views 100000]`
- 검색어 예: "코미디 쇼츠", "요리 레시피", "운동 루틴", "여행 vlog", "재테크"
- 결과: 조회수·길이·채널·업로드일·조회수/일(velocity)·링크, velocity 순 정렬 + CSV(`trend_<검색어>.csv`)
- 분야별 반복 실행: 분야 목록을 돌려 각각 상위 10개를 비교한다.
## 주의
- YouTube가 클라우드 IP를 봇으로 막으면 실패한다. 이 경우 사용자 PC(로컬 세션)에서 실행하거나 `--cookies-from-browser chrome`을 붙인다.
- 조회수만 보지 말고 '채널 평균 대비 몇 배'(outlier)를 본다: `--channel-median` 옵션으로 각 채널 최근 영상 중앙값과 비교.
- 다운로드는 본인 소유/라이선스 영상 또는 분석(학습) 목적에 한정한다. 남의 영상을 그대로 올리면 저작권·재사용 콘텐츠 정책 문제가 생긴다. 편집해 올릴 땐 원작자 허락/라이선스를 확인한다.
