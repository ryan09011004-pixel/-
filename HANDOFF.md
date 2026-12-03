# Handoff

> Updated: 2026-12-03
> Repo: ryan09011004-pixel/- , 작업 브랜치 `claude/zen-maxwell-m2wrr6` (main보다 앞서 있음. 새 세션은 이 브랜치로 열 것)

## 프로젝트
Claude Agent SDK 투자 대가 5인 AI 재현 에이전트(버핏·그레이엄·린치·달리오·소로스, `agents/<name>/`)를 검증된 무료 원문으로 키우고, 오프라인 도구와 GPT 교차 채점으로 품질을 관리한다. 사용자는 한국어, 폰 사용.

## 상시 규칙 (사용자 결정)
- 항상 한국어, 과정 설명 최소화, 결과는 짧게.
- **돈 나가는 일 금지**: 유료 API, SDK 에이전트 실행(`python -m *_agent`), 모델 채점 금지. 실행 전 사용자 OK 필요.
- **주식 추측·판단·분석 요청은 항상 에이전트 패널로** (`investor-panel` 스킬: `agents/panel.py evidence`, `compare.py`, 답변 구조 + `panel.py check` + `panel.py report`). 보기 쉽게 표와 짧은 요약으로. 바꾸는 건 사용자가 나중에 직접 말함.
- 답변 구조: 머리글 / `### 분석` / `### 쉬운 요약`(정확히 3줄, 각 (추정)) / `### 찬성·반대`. 가격 금액·가격 도달 조건·예측·매수매도 지시 금지. 인용·사례는 검증된 ID만.
- 에이전트를 만들면 만들었다고 명시. GPT 채점 묶음은 매번 새 GPT 채팅에.
- 커밋 메시지에 모델명 금지, 끝에 attribution 줄. PR은 요청 시에만.
- 세션 시작 시 열린 PR 확인(CLAUDE.md 지침 참고).

## 현재 상태
- 5개 에이전트 완성, `python agents/check_all.py` 통과(테스트 91개). 모두 새 구조(찬성·반대 포함)이지만 **새 구조로의 GPT 재채점은 아직 안 함**. 이전 채점: 버핏 2.0, 그레이엄 1.8, 린치 2.0, 달리오 1.7, 소로스 v7까지.
- 차트 영상 15개 정리와 백테스트: `agents/research/chart_video_lessons.md`. 결론: 검증한 규칙(피보나치, 추세선, 지지저항, 캔들 등)은 같은 방향 무작위 기준보다 나은 것이 없었음.
- 2026-12-02 설치: `trader-kr-*` 17개(day-trader-skill-kr), `trader-*` 11개(미국, Jakeschincariol/trader-skill), k-skill 금융 11개, `.mcp.json`의 korea-stock-mcp. 삭제: edge-* 7개, mt5-robot-tester, manifoldbt-backtester, skill-designer 등 14개.
- 자동 압축 85% 설정(`.claude/settings.json`).
- 한화시스템 5인 패널 실행(2026-12-03): 재무 숫자 일부 비어 있었음(Yahoo 401). 소로스 단계 가설 "붕괴 의심".

## 막힌 것 / 다음 단계
1. **DART 키**: 사용자가 opendart.fss.or.kr에서 발급해 환경 설정의 환경변수 `DART_API_KEY`, `API_K_DART`에 직접 입력해야 함(폼 방식은 DART가 쿼리 파라미터 인증이라 안 맞음). `opendart.fss.or.kr` 호스트는 이미 허용됨. 새 세션에서 `trader-kr-earnings`, `trader-kr-masters`로 한화시스템 실적·재무 확인.
2. korea-stock-mcp는 이번 세션에서 연결 시간 초과. KRX 키(승인 약 1일) 필요, 급하지 않음.
3. 새 구조로 5명 답변 GPT 재채점. 남은 감점: 소로스 T01·T02·T05, 그레이엄 T06·T10, 달리오 T04·T07·T10.
4. 에이전트 차트 설명에 "검증된 우위 없음, 위험 관리 도구로만" 반영.
5. 남은 영상 학습: 피보나치 3번(Trade Prime), 각 주제 5위 이하. 유튜브는 클라우드 IP가 막혀 사용자가 자막을 붙여넣거나 `agents/research/fetch_captions.py`를 사용자 컴퓨터에서 실행.

## 환경 메모
- 클라우드 컨테이너, 프록시 뒤. 허용 호스트는 환경 설정에서 관리(`update_environment`). 승인 카드는 Claude가 대신 누를 수 없음.
- Yahoo 재무(`.info`)가 가끔 401. 가격 데이터는 대체로 됨.
- venv/스크래치패드는 새 세션에서 사라짐: `pip install yfinance pyyaml numpy matplotlib pytest`.
- 한국 종목 티커는 `.KS`/`.KQ`. ETF는 재무 점검표가 "확인 불가".
- Fact-Forcing Gate 훅: 첫 Bash·새 파일·삭제 명령 전에 사용자 요청과 명령 목적을 먼저 말해야 통과.
