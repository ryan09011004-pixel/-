# 1회차 정답·해설

**1. 정답 ②** (2주차 · 합본 p.20 · 2022 vs 2026 AI)
   2022: ChatGPT에게 질문 → 텍스트 답변(QUESTION→ANSWER). 2026: 목표 제시→검색→파일 분석→프로그램 조작→여러 AI 협업→결과물 제작→행동(GOAL→PLAN→TOOLS→ACTION).

**2. 정답 ②** (2주차 · 합본 p.26 · LLM이란)
   대규모 데이터 → Transformer → Pre-training → Foundation Model → Post-training → Chat/Reasoning/Agent. '다음 단어를 맞히는 AI가 어떻게 코딩·수학·기획까지 할 수 있을까?' 핵심: LLM은 단순한 챗봇이 아니라 다양한 능력의 출발점이 되는 범용 기반 모델이다.

**3. 정답 ③** (2주차 · 합본 p.30 · 단어 임베딩)
   단어는 다차원 공간의 한 점(벡터)이다. 예: 사과·배·바나나·과일은 가까운 위치. 단어의 의미는 숫자 자체가 아니라 숫자 패턴과 단어 사이의 관계(거리)에서 드러나며, 문맥에 따라 벡터 사이의 관계가 달라진다.

**4. 정답 ①** (2주차 · 합본 p.35 · Parameter와 MoE)
   Llama 4 Maverick은 Total 400B·Active 17B, Scout는 Total 109B·Active 17B(MoE). 모델 능력은 Parameters×Data×Architecture×Post-training×Inference Compute×Tools×Agent Harness의 복합 결과. GPT-4·5.6·6 등의 공식 Parameter 수는 공개되지 않았다.

**5. 정답 ③** (2주차 · 합본 p.40 · Bad → Better Prompt)
   BETTER는 목표(대학 1학년에게 2026 AI 산업 변화 설명)·기준시점(2026년 9월)·범위(기술·일자리·교육 각 1개)·근거(신뢰할 수 있는 최근 공개자료)·조건(사실과 전망 구분)·출력(800자 이내, 표 1개, 핵심문장 3개)을 지정한다.

**6. 정답 ③** (5주차 · 합본 p.51 · Context 품질)
   TOO LITTLE(정보 부족·추측 증가) / RIGHT CONTEXT(정확·근거·Focus) / TOO MUCH(Noise 증가·중요정보 묻힘·비용 증가). Context는 많다고 좋은 게 아니라 신호 대비 잡음이 중요.

**7. 정답 ④** (5주차 · 합본 p.54 · Context Window)
   BIG DESK ≠ ORGANIZED DESK. 큰 책상이 곧 정리된 책상은 아니다. CONTEXT WINDOW ↑ ≠ CONTEXT QUALITY ↑ (ALL DATA는 노이즈·비용·시간 증가, RIGHT DATA가 정확).

**8. 정답 ①** (5주차 · 합본 p.60 · Model Routing)
   '어떤 AI가 최고인가?'가 아니라 '이 작업을 어떤 모델에 보내야 하는가?'. EASY(분류·포맷변환·짧은 요약)→Light model / PROFESSIONAL(보고서·분석·코딩)→General model / FRONTIER(고난도 추론·장기 Agent·Computer Use)→Frontier model.

**9. 정답 ④** (5주차 · 합본 p.64 · 모델 벤치마크 루브릭)
   Factual Fidelity 30 · Instruction Following 20 · Reasoning 20 · Structure 10 · Unsupported Claims 10 · Efficiency 5 · Latency 5 = 100. '가장 좋은 답변과 가장 효율적인 답변은 같은 모델이었는가?'

**10. 정답 ②** (6주차 · 합본 p.75 · Design the Board)
   판의 7요소: Goal·Context·Data·Tools·Workflow·Constraint·Evaluation. Prompt는 이 판을 구성하는 하나의 부품일 뿐이다.

**11. 정답 ②** (6주차 · 합본 p.78 · Human+AI 시너지)
   Decision task에서는 시너지가 어렵고 Creation task에서는 상대적으로 유리. 핵심 질문은 'AI를 쓸까?'가 아니라 WHO SHOULD DO WHAT?

**12. 정답 ③** (8주차 · 합본 p.96 · 사서(Librarian))
   검색 결과를 모으는 것 ≠ 근거 자료를 선정하는 것. Signal을 남기고 Noise를 줄인다. NotebookLM: 자료를 넣는다 → 묻는다 → 원문을 확인한다.

**13. 정답 ④** (8주차 · 합본 p.104 · AI 학습 OS)
   계획→학습→시험→산출→검증→개선. 실습: 나의 7일 AI 학습 OS (DAY1 목표 → 자료 → 이해 → 작성 → 관점 → 검증 → 회고).

**14. 정답 ①** (9주차 · 합본 p.120 · 지침·메모리·기록·학습)
   지침=앞으로 어떻게 답할지 정한 규칙 / 메모리=이후 대화에 참고할 맥락 / 기록=대화를 계정에 보관할지 여부 / 모델 학습=서비스 개선에 대화를 쓸지 여부. 민감정보(비밀번호·주민번호·타인 개인정보·미공개 자료)는 입력 금지.

**15. 정답 ④** (9주차 · 합본 p.137 · ChatGPT 공부 모드)
   일반 채팅에서 '공부'를 선택하거나 @study로 시작. 프로젝트·임시 채팅·GPT 대화에서는 공부 옵션을 선택할 수 없다.

**16. 정답 ②** (10주차 · 합본 p.149 · AI에게 허용한 범위)
   허용 범위 3단계: 읽기·초안 작성 / 저장·수정(어느 파일까지 바꿀지) / 발송·게시·결제(대상과 조건 확인·승인). 초안 작성과 실제 발송은 서로 다른 권한. 자료가 없거나 조건이 충돌하면 멈추고 질문한다.

**17. 정답 ②** (11주차 · 합본 p.163 · 직업·직무·과업)
   직업=사회적 직업군 / 직무=조직에서 맡는 책임 묶음 / 과업=실제 수행하는 개별 활동. '직업이 사라진다'는 예측(전망)과 '과업 일부를 AI가 맡는다'는 관찰(지금의 변화)을 구별. 예: 항공 지연 안내문 작성은 과업.

**18. 정답 ①** (11주차 · 합본 p.172 · 자동화 vs 증강)
   자동화(요청→AI→완료, 반복·정형 업무를 AI가 주도)와 증강(사람↔AI↔검토, 질문·피드백·수정으로 협력)을 구별. 나머지는 별도 분류.

**19. 정답 ④** (14주차 · 합본 p.227 · 답변 검증 체크포인트)
   4가지는 사실성·근거·편향·최신성. 흐름: 생성 → 검증(사실·근거·편향·최신성) → 판단(수용·수정·보완). 핵심: AI의 답변은 초안이다. 최종 판단은 사람의 몫이다.

**20. 정답 ②** (14주차 · 합본 p.232 · 바이브 코딩)
   과정: 아이디어 정의 → AI에게 설명 → 코드·결과 확인 → 수정·개선(피드백으로 반복). 도구 예: ChatGPT(Canvas)·Claude(Artifacts)·v0·Replit·Bolt.new. Takeaway: 아이디어를 실제 작동하는 서비스로 바꾸는 가장 빠른 방법.

