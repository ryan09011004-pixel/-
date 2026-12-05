# 1회차 정답·해설

**1. 정답 ②** (2주차 · 합본 p.9 · 철학: 마음과 계산)
   방 안의 사람은 규칙서(Syntax)에 따라 기호를 맞출 뿐 중국어를 이해하지 못한다. 그래서 AI는 프롬프트의 '형태'를 조합할 뿐 '의미'를 느끼지 못한다. (튜링=테스트 / 퍼트남=계산·기능주의 / 괴델=불완전성 정리와 구별)

**2. 정답 ①** (2주차 · 합본 p.27 · Transformer)
   Transformer는 앞에서부터 읽는 것이 아니라 문장 속 모든 단어(토큰) 사이의 관계를 계산한다. Attention = 어떤 정보에 더 주목해야 하는지를 계산하는 메커니즘.

**3. 정답 ④** (2주차 · 합본 p.22 · AI 70년 역사)
   1950s~80s 규칙 기반 → 1990s~2011 머신러닝 → 2012~2021 딥러닝(AlexNet·AlphaGo·Transformer) → 2022~2024 생성형 AI(ChatGPT) → 2025~2026 에이전틱 AI. 'AI의 역사는 답을 맞히는 기계에서 일을 수행하는 시스템으로의 진화'.

**4. 정답 ③** (2주차 · 합본 p.33 · LLM 학습 단계)
   순서: Pre-training → SFT → Preference/Human Feedback → Reasoning Post-training → Agent & Alignment Training. 결과: Chat / Reasoning / Multimodal / Agent.

**5. 정답 ②** (2주차 · 합본 p.39 · Prompt 기본)
   4요소는 Instruction·Context·Input·Output Format. 'Prompt는 단순한 질문이 아니라 인간의 의도를 AI가 실행 가능한 형태로 표현한 명세(specification)' → 좋은 Prompt는 좋은 질문이 아니라 좋은 업무 명세에 가깝다.

**6. 정답 ④** (2주차 · 합본 p.42 · Prompt Engineer 직업?)
   독립 직업명은 희소하지만 AI 활용 역량은 거의 모든 직무의 공통역량으로 확산 중. OLD: Prompt Engineer → NOW: 거의 모든 직무 + AI. (WEF Future of Jobs 2025: AI·데이터 직군은 가장 빠르게 성장하는 직업군)

**7. 정답 ①** (5주차 · 합본 p.50 · Context Engineering)
   2023 Prompt Engineering(어떤 문장을 쓸까?)에서 2026 Context Engineering(AI가 무엇을 보고 일하게 할까?)으로. 이제는 '어떻게 말할까?'보다 'AI가 무엇을 보게 할까?'.

**8. 정답 ③** (5주차 · 합본 p.51 · Context 품질)
   TOO LITTLE(정보 부족·추측 증가) / RIGHT CONTEXT(정확·근거·Focus) / TOO MUCH(Noise 증가·중요정보 묻힘·비용 증가). Context는 많다고 좋은 게 아니라 신호 대비 잡음이 중요.

**9. 정답 ④** (5주차 · 합본 p.54 · Context Window)
   BIG DESK ≠ ORGANIZED DESK. 큰 책상이 곧 정리된 책상은 아니다. CONTEXT WINDOW ↑ ≠ CONTEXT QUALITY ↑ (ALL DATA는 노이즈·비용·시간 증가, RIGHT DATA가 정확).

**10. 정답 ③** (5주차 · 합본 p.56 · Temperature·Reasoning)
   Temperature는 출력 확률 분포에서 안정(보수적)↔다양(창의적) 표현을 고르는 값. Reasoning Effort는 Low~Max로 추론 자원을 배분. 프롬프트 튜닝의 중심이 '다음 단어의 확률 조정'에서 '추론 자원의 배분'으로 이동.

**11. 정답 ①** (5주차 · 합본 p.62 · 모델 비교 실험)
   WRONG TEST는 GPT→Question A, Claude→Question B, Gemini→Question C처럼 조건이 달라 비교 불가능. FAIR TEST는 Only MODEL CHANGES. 실험 전 체크: 새 대화·같은 데이터·같은 프롬프트·검색 조건·출력 요구.

**12. 정답 ②** (5주차 · 합본 p.61 · 모델 비용)
   모델 가격보다 중요한 것은 '성공한 작업 1건의 비용'(COST / SUCCESSFUL TASK). A: $0.30×3=$0.90, B: $0.60×1=$0.60.

**13. 정답 ①** (5주차 · 합본 p.60 · Model Routing)
   '어떤 AI가 최고인가?'가 아니라 '이 작업을 어떤 모델에 보내야 하는가?'. EASY(분류·포맷변환·짧은 요약)→Light model / PROFESSIONAL(보고서·분석·코딩)→General model / FRONTIER(고난도 추론·장기 Agent·Computer Use)→Frontier model.

**14. 정답 ③** (5주차 · 합본 p.65 · 에이전트와 안전)
   Chatbot은 틀린 '답'이 문제지만 Agent는 틀린 '행동'(부적절한 작업·데이터 유출·원치 않는 실행)이 문제. 안전한 에이전트 필수 요소: Goal(목표)·Permission(권한)·Boundary(경계)·Confirmation(승인)·Verification(검증). 프롬프트 주입에도 주의.

**15. 정답 ④** (5주차 · 합본 p.66 · 5주차 통합정리)
   01 User Goal → 02 Prompt → 03 Context → 04 Reasoning → 05 Model Routing → 06 Tools/Agent → 07 Evaluation & Verification → 08 Human Judgment(최종 판단). 좋은 답은 우연이 아니라 체계적인 설계에서 나온다.

**16. 정답 ②** (6주차 · 합본 p.77 · Problem Framing)
   Problem Solving = 주어진 문제를 빠르고 정확하게 해결 / Problem Framing = 올바른 문제를 발견하고 다시 정의(Schön의 Reflection-in-Action, Dorst의 Frame Creation). 학생식당 만족도 예 → WHAT IS THE REAL PROBLEM?

**17. 정답 ③** (6주차 · 합본 p.76 · 챗봇→에이전트)
   챗봇=질문에 답하는 대화형 AI, 에이전트=목표 달성을 위해 Goal→Plan→Search→Use Tools→Create→Check→Revise를 수행하는 자율형 AI. ASKING → ORCHESTRATING. (Anthropic 2024 Building effective agents)

**18. 정답 ②** (6주차 · 합본 p.78 · Human+AI 시너지)
   Decision task에서는 시너지가 어렵고 Creation task에서는 상대적으로 유리. 핵심 질문은 'AI를 쓸까?'가 아니라 WHO SHOULD DO WHAT?

**19. 정답 ①** (8주차 · 합본 p.98 · ALTER)
   ALTER = A 조언자(방향) · L 사서(Signal 남기고 Noise 줄이기) · T 튜터(TEACH ME ≠ TEST ME) · E 편집자(구체적 피드백 반복) · R 룸메이트(다른 분야의 질문 빌리기).

**20. 정답 ④** (8주차 · 합본 p.104 · AI 학습 OS)
   계획→학습→시험→산출→검증→개선. 실습: 나의 7일 AI 학습 OS (DAY1 목표 → 자료 → 이해 → 작성 → 관점 → 검증 → 회고).

**21. 정답 ③** (9주차 · 합본 p.114 · 맞춤 지침 범위)
   계정 전체=오래 유지되는 선호도 / 프로젝트=한 과목·팀 과제의 규칙(충돌 시 프로젝트 지침이 전역 맞춤 지침보다 우선) / 대화 프롬프트=지금 처리할 구체적 질문.

**22. 정답 ①** (9주차 · 합본 p.120 · 지침·메모리·기록·학습)
   지침=앞으로 어떻게 답할지 정한 규칙 / 메모리=이후 대화에 참고할 맥락 / 기록=대화를 계정에 보관할지 여부 / 모델 학습=서비스 개선에 대화를 쓸지 여부. 민감정보(비밀번호·주민번호·타인 개인정보·미공개 자료)는 입력 금지.

**23. 정답 ②** (10주차 · 합본 p.148 · 결과 검토)
   결과 검토는 원문과의 대조. AI의 재검토 답변도 원문과 대조, 문장마다 근거가 있는지 직접 확인. 초안 작성과 실제 발송(권한)은 서로 다르다.

**24. 정답 ④** (10주차 · 합본 p.153 · 시간·비용 계산)
   직접비를 뺀 금액 50,000원 ÷ 4시간 = 12,500원 (2시간이면 25,000원). 검토와 수정에 쓴 시간도 작업 시간. 순이익이 아님에 주의.

**25. 정답 ②** (11주차 · 합본 p.163 · 직업·직무·과업)
   직업=사회적 직업군 / 직무=조직에서 맡는 책임 묶음 / 과업=실제 수행하는 개별 활동. '직업이 사라진다'는 예측(전망)과 '과업 일부를 AI가 맡는다'는 관찰(지금의 변화)을 구별. 예: 항공 지연 안내문 작성은 과업.

**26. 정답 ③** (11주차 · 합본 p.173 · Jagged Frontier)
   '들쑥날쑥한 경계'. 능력 범위 내 18개 과업: 12.2% 더 많이 완료, 25.1% 더 빠름. 범위 밖: 정답 가능성 19% 낮음. 같은 AI도 과업에 따라 도움이 되기도 해가 되기도 하므로 전문가의 판단이 필요.

**27. 정답 ④** (11주차 · 합본 p.174 · 비판적 사고와 신뢰)
   맹신(AI 답변 복사→검증 노력↓) vs 검증(근거 열기→원문 대조→수정(통합)→검증 노력↑). 인간의 역할은 사실 확인·응답 통합·과업 감독의 '관리하는 쪽'으로 이동.

**28. 정답 ①** (13주차 · 합본 p.208 · 재무 읽기(CLASS101))
   매출 감소와 영업흑자는 동시에 나타날 수 있고 현금흐름은 따로 확인해야 한다. 투자 유치와 영업손익은 별도 항목, 우선주 비율 ≠ 투자자 지분율, 투자금 ≠ 창업자 개인 수익.

**29. 정답 ④** (14주차 · 합본 p.229 · AI 에이전트 위임)
   범위(어떤 업무까지)·권한(도구·데이터 접근)·기준(품질·형식·정확도)·책임(최종 판단·승인은 사람). '맡기는 것과 방치하는 것은 다르다.' 흐름: 목표 설정→과업 분해→도구 사용→결과 검토→사람의 승인.

**30. 정답 ①** (14주차 · 합본 p.230 · 프롬프트·컨텍스트·Skills·MCP)
   지시(Instruction)→이해(Context)→수행절차(Skills)→연결된 실행(MCP). Takeaway: 좋은 결과는 좋은 지시를 넘어 좋은 환경에서 나온다. (14주차 SL11)

