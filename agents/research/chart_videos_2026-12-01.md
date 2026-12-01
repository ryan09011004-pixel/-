# 차트 읽기·피보나치·추세선 유튜브 자료 (조회수 순, 2026-12-01 조사)

**한계**: 클라우드 IP는 유튜브가 자막을 막아(HTTP 429) 영상 내용(자막)은 읽지 못했습니다. 아래는 조회수 순위, 채널, 영상에 달린 챕터(목차)와 설명만입니다. 영상에서 '이렇게 가르친다'는 목차 수준이며, 효과를 검증한 자료가 아닙니다. 효과는 `backtest_chart.py`로 따로 검증했습니다.

## 피보나치 되돌림

| 조회수 | 채널 | 제목 | 목차(챕터) |
|---:|---|---|---|
| 2,147,418 | Pushkar Raj Thakur: Stock Market Educator 📈 | [Fibonacci Retracement Trading Strategy in Share Market | Technical Ana](https://www.youtube.com/watch?v=FB4F-6njl3E) | - |
| 1,844,571 | The Moving Average | [Fibonacci Retracement explained in under 5 minutes](https://www.youtube.com/watch?v=nYKpik-o8zI) | Intro / Fibonacci Retracement Tool / Market Structure / Take Profit Levels / Pullback Moves / Outro |
| 1,347,505 | Trade Prime | [Fibonacci Trading Course: 3 Advanced Stategies Revealed](https://www.youtube.com/watch?v=Xu8d1K9SMsA) | - |
| 1,096,742 | Wysetrade | [Ultimate Fibonacci Trading Course (Retracement, Extension, Expansion)](https://www.youtube.com/watch?v=oVMeymdZwWI) | - |

## 추세선 긋기

| 조회수 | 채널 | 제목 | 목차(챕터) |
|---:|---|---|---|
| 2,168,173 | Tori Trades | [How To Trade TRENDLINES In UNDER 17 Minutes](https://www.youtube.com/watch?v=yHAC0xtBR2Q) | Masterclass introduction / Drawing accurate trendlines / Trading strategies / Risk management / Real-world example and tips |
| 1,173,340 | Data Trader | [The BEST Trend Line Trading Guide You'll EVER FIND](https://www.youtube.com/watch?v=bq96s64K2YM) | - |
| 1,065,479 | Brad Goh (The Trading Geek) | [Revealing my SECRET Trendline Break Strategy](https://www.youtube.com/watch?v=FjxG1-dGzyU) | - |
| 991,514 | Tori Trades | [Once you master this strategy, trading becomes EASY](https://www.youtube.com/watch?v=TuXOgkcYw9E) | - |

## 지지·저항

| 조회수 | 채널 | 제목 | 목차(챕터) |
|---:|---|---|---|
| 2,604,599 | Brad Goh (The Trading Geek) | [How to Master Support & Resistance Levels (All You Need to Know)](https://www.youtube.com/watch?v=8-x2S8owxYQ) | - |
| 1,994,080 | Wysetrade | [How To Find Support And Resistance Levels (Easily)](https://www.youtube.com/watch?v=k4PIea7hTZI) | Intro / What is support and resistance / Traits of support and resistance / Applying the criteria / Drawing in lines or zones |
| 1,857,774 | The Trading Channel (The Trading Channel) | [Master The Support and Resistance Trading Strategy: ALL YOU NEED TO KN](https://www.youtube.com/watch?v=MSzOocvljqc) | Intro / What is Support and Resistance / How to Use Frequency / Double Bottom Trade / Risk Management / GBPUSD / USDJPY / AUDUSD |
| 1,417,172 | The Trading Channel (The Trading Channel) | [Beginners Guide To SUPPORT & RESISTANCE (A Simple Strategy That Actual](https://www.youtube.com/watch?v=C2qRW9_via4) | - |

## 차트 읽기(초보)

| 조회수 | 채널 | 제목 | 목차(챕터) |
|---:|---|---|---|
| 3,816,490 | Umar Punjabi | [How to Read Trading Charts Like a Pro (Full 35-Minute Course)](https://www.youtube.com/watch?v=gfGMtIoPJyY) | - |
| 2,671,890 | Wysetrade | [How To Read Candlestick Charts FAST (Beginner's Guide)](https://www.youtube.com/watch?v=AOz1YPOKvEs) | - |
| 1,869,414 | Jason Graystone | [Trading Explained For Complete Beginners - In 17 Minutes](https://www.youtube.com/watch?v=8LRQIDAzyv8) | - |
| 1,335,576 | Ross Cameron - Warrior Trading | [How to Read Candlestick Shapes & Charts (with ZERO experience)](https://www.youtube.com/watch?v=myUKta-wicQ) | Intro / Inspiration / Stock Example / Anatomy of Candlesticks / Long Body Candlestick / Market Sentiment / Short Body Candles / Short Body Example |

## 목차로 본 공통 주제
- 피보나치: 도구 사용법 → 시장 구조(추세 방향) → 익절 구간 → 되돌림 진입 순서로 가르침.
- 지지·저항: 정의 → 특징(여러 번 닿은 곳) → 선 대신 구간으로 그리기 → 이중 바닥 같은 거래 → 위험 관리.
- 추세선: 정확히 그리는 법 → 거래 전략(이탈·재진입) → 위험 관리 → 실전 예시.
- 차트 읽기: 캔들 구조(몸통, 꼬리) → 시장 심리 → 캔들 변형(도지 등) → 예시 종목.

## 검증 결과(같은 규칙을 NVDA와 10종목에 적용)
`python agents/backtest_chart.py NVDA --pool AAPL MSFT AMZN GOOGL META TSLA AVGO AMD ORCL` — 피보나치 구간과 통제 구간의 반등률 차이는 통계적으로 없었고(p 0.5~0.98), 지지 추세선 접촉도 기준선보다 낫지 않았습니다. 가르치는 내용 중 '피보나치 구간이 특별히 잘 반등한다'는 데이터로 확인되지 않았습니다.
