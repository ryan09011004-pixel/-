# 3회차 정답·해설

**1. 정답 ②** (2주차 · 합본 p.24 · Chatbot·Copilot·Agent)
   Chatbot: QUESTION→ANSWER / Copilot: QUESTION→SUPPORT(검색·비교·표 생성) / Agent: GOAL→PLAN→TOOL→ACTION→CHECK. '2022년 AI에게는 질문했다. 2026년 AI에게는 일을 맡긴다.'

**2. 정답 ①** (2주차 · 합본 p.29 · Transformer와 GPU)
   CPU=소수의 강한 코어로 순차 처리, GPU=많은 코어로 동시 처리. Transformer는 '많은 데이터를 동시에 계산하는 모델'이라 병렬 연산에 강한 GPU에서 특히 효율적이다.

**3. 정답 ③** (2주차 · 합본 p.34 · RLHF 이후 인간의 역할)
   과거 Chatbot 시대(출력 중심): 어느 답변이 더 좋은가? 현재 Agent 시대(결정과 행동 중심): 이 행동이 맞는가? 어디까지 허용할 것인가? 주요 역할: 목표 설정·행동 범위 승인·위험 점검·결과 검증·지속적 감독.

**4. 정답 ②** (2주차 · 합본 p.39 · Prompt 기본)
   4요소는 Instruction·Context·Input·Output Format. 'Prompt는 단순한 질문이 아니라 인간의 의도를 AI가 실행 가능한 형태로 표현한 명세(specification)' → 좋은 Prompt는 좋은 질문이 아니라 좋은 업무 명세에 가깝다.

**5. 정답 ①** (5주차 · 합본 p.50 · Context Engineering)
   2023 Prompt Engineering(어떤 문장을 쓸까?)에서 2026 Context Engineering(AI가 무엇을 보고 일하게 할까?)으로. 이제는 '어떻게 말할까?'보다 'AI가 무엇을 보게 할까?'.

**6. 정답 ①** (5주차 · 합본 p.53 · Token Budget)
   LOW VALUE: 중복 설명·불필요한 문장·관련 없는 자료. HIGH VALUE: 핵심근거·성공조건·평가기준·필요한 데이터. 'Token을 다시 배우지 않는다, 이제 예산으로 본다 — 중요한 정보에 Token을 배분하라.'

**7. 정답 ③** (5주차 · 합본 p.56 · Temperature·Reasoning)
   Temperature는 출력 확률 분포에서 안정(보수적)↔다양(창의적) 표현을 고르는 값. Reasoning Effort는 Low~Max로 추론 자원을 배분. 프롬프트 튜닝의 중심이 '다음 단어의 확률 조정'에서 '추론 자원의 배분'으로 이동.

**8. 정답 ①** (5주차 · 합본 p.62 · 모델 비교 실험)
   WRONG TEST는 GPT→Question A, Claude→Question B, Gemini→Question C처럼 조건이 달라 비교 불가능. FAIR TEST는 Only MODEL CHANGES. 실험 전 체크: 새 대화·같은 데이터·같은 프롬프트·검색 조건·출력 요구.

**9. 정답 ④** (5주차 · 합본 p.66 · 5주차 통합정리)
   01 User Goal → 02 Prompt → 03 Context → 04 Reasoning → 05 Model Routing → 06 Tools/Agent → 07 Evaluation & Verification → 08 Human Judgment(최종 판단). 좋은 답은 우연이 아니라 체계적인 설계에서 나온다.

**10. 정답 ②** (6주차 · 합본 p.77 · Problem Framing)
   Problem Solving = 주어진 문제를 빠르고 정확하게 해결 / Problem Framing = 올바른 문제를 발견하고 다시 정의(Schön의 Reflection-in-Action, Dorst의 Frame Creation). 학생식당 만족도 예 → WHAT IS THE REAL PROBLEM?

**11. 정답 ②** (8주차 · 합본 p.92 · Advisor의 다섯 질문)
   Destination(무엇을 배울까)·Baseline(지금 수준은)·Sequencing(순서는)·Cut List(무엇을 뺄까)·Milestones(성취 증거는). 좋은 Advisor는 답을 대신 주지 않고 배울 방향을 정한다.

**12. 정답 ①** (8주차 · 합본 p.98 · ALTER)
   ALTER = A 조언자(방향) · L 사서(Signal 남기고 Noise 줄이기) · T 튜터(TEACH ME ≠ TEST ME) · E 편집자(구체적 피드백 반복) · R 룸메이트(다른 분야의 질문 빌리기).

**13. 정답 ①** (9주차 · 합본 p.116 · AI 입력 금지 정보)
   승인 전 입력 금지 4가지: 비밀번호·주민등록번호 / 학생·환자 명단 등 타인 개인정보 / 비공개 시험지·기업 기밀·미공개 연구 자료. 실습은 가상의 이름·숫자·과제로 대체(실명→학생 A, 학번·전화번호→가상 번호, 팀 명단 원본→가상 팀 명단).

**14. 정답 ①** (9주차 · 합본 p.135 · 지침 충돌 우선순위)
   전역 맞춤 지침=계정의 평소 대화·오래 유지할 선호도 / 프로젝트 지침=현재 프로젝트 안에서만. 예: 전체는 한국어 설명이지만 영어회화 프로젝트는 영어 질문. 과목별 프로젝트를 분리하면 맥락 충돌을 줄이기 쉽다.

**15. 정답 ②** (10주차 · 합본 p.148 · 결과 검토)
   결과 검토는 원문과의 대조. AI의 재검토 답변도 원문과 대조, 문장마다 근거가 있는지 직접 확인. 초안 작성과 실제 발송(권한)은 서로 다르다.

**16. 정답 ④** (10주차 · 합본 p.153 · 시간·비용 계산)
   직접비를 뺀 금액 50,000원 ÷ 4시간 = 12,500원 (2시간이면 25,000원). 검토와 수정에 쓴 시간도 작업 시간. 순이익이 아님에 주의.

**17. 정답 ④** (11주차 · 합본 p.170 · WEF 핵심 역량)
   순위와 증가율이 아니라 2025년 핵심 역량 평가 비율이다. 기업 설문이지 개인 운명표가 아니다. 빠르게 중요성이 커질 역량: AI, 빅데이터, 보안, 기술 문해력.

**18. 정답 ④** (11주차 · 합본 p.174 · 비판적 사고와 신뢰)
   맹신(AI 답변 복사→검증 노력↓) vs 검증(근거 열기→원문 대조→수정(통합)→검증 노력↑). 인간의 역할은 사실 확인·응답 통합·과업 감독의 '관리하는 쪽'으로 이동.

**19. 정답 ①** (14주차 · 합본 p.230 · 프롬프트·컨텍스트·Skills·MCP)
   지시(Instruction)→이해(Context)→수행절차(Skills)→연결된 실행(MCP). Takeaway: 좋은 결과는 좋은 지시를 넘어 좋은 환경에서 나온다. (14주차 SL11)

**20. 정답 ①** (14주차 · 합본 p.239 · Mollick의 네 가지 강점)
   Deep Knowledge(한 분야의 깊은 전문 이해) · Wide Knowledge · Taste · Agency. 전문성 + 융합적 시야 + 감식안 + 실행력이 결합될 때 AI 시대에도 지속 가능한 경쟁력을 갖춘다.

