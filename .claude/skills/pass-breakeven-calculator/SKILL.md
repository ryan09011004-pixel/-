---
name: pass-breakeven-calculator
description: 일정의 날짜별 이동 요금을 합산해 교통 패스를 사는 게 이득인지, 어떤 조합(패스 A 2일 + 교통카드 등)이 가장 싼지 계산한다. "JR패스 본전 뽑아?", "패스 사는 게 나아 그냥 타는 게 나아?", "교통비 얼마 나와?", "어떤 패스 조합이 제일 싸?" 같은 요청이나 transit-pass-finder가 후보를 찾은 직후에 쓴다.
---

# 교통 패스 손익 계산 (Pass Break-even Calculator)

`transit-pass-finder`가 찾은 패스 후보와 날짜별 이동을 받아 **가장 싼 조합**을 계산한다.

## 1. 입력 만들기

날짜별 이동 구간과 **개별 요금**(교통카드/편도 승차권 기준)을 조사해 JSON으로 만든다. 요금은 공식 요금 검색(일본: 각 철도사 운임 검색·Jorudan·NAVITIME, 한국: 코레일·지하철 요금, 유럽: 각 철도사 공식) 으로 확인한다.

```json
{
  "currency": "JPY",
  "trips": [
    {"day": 1, "from": "간사이공항", "to": "난바", "fare": 970, "operator": "Nankai"},
    {"day": 2, "from": "오사카", "to": "교토", "fare": 580, "operator": "JR"},
    {"day": 2, "from": "교토", "to": "오사카", "fare": 580, "operator": "JR"}
  ],
  "passes": [
    {"name": "패스 이름", "price": 0, "days": 2, "consecutive": true,
     "covers": ["JR"]}
  ]
}
```

- `covers`: 패스가 적용되는 `operator` 목록. `"*"`는 전부.
- `consecutive: false`면 유효기간 안에서 아무 날이나 고를 수 있는 선택일 패스.
- `valid_window`(선택): 선택일 패스가 쓰일 수 있는 기간 일수.

## 2. 계산 실행

```bash
python3 .claude/skills/pass-breakeven-calculator/scripts/pass_breakeven.py trips.json
```

스크립트는 패스를 0~여러 개 조합하고, 각 패스를 어느 날짜에 개시할지 전부 시도해 **총비용이 가장 낮은 조합**을 찾는다 (같은 날 같은 구간을 두 패스가 중복 커버하면 한 번만 계산). 결과는 순위표와 날짜별 커버 내역으로 나온다.

## 3. 결과 해석 → 출력

```markdown
## 교통비 비교 (요금 확인 <날짜>)

| 순위 | 조합 | 총비용 | 개별 요금 대비 |
|---|---|---|---|
| 1 | 패스 X (Day2-3 개시) + 나머지 교통카드 | ¥8,900 | -¥1,240 |
| 2 | 패스 없이 교통카드만 | ¥10,140 | 0 |

**결론**: ...
**손익분기**: 패스 X는 Day2-3에 개별 요금이 ¥N 이상일 때 이득 (지금 일정 ¥M)
**돈 외의 고려**: 좌석 지정 무료, 표 사는 시간 절약, 일정 변경 시 손해 위험
```

## 4. 원칙

- 요금이 확인 안 된 구간은 `"fare": null`로 두지 말고 사용자에게 추정치임을 밝히고 넣는다 (`"estimated": true`).
- 차이가 5% 이내면 "비용은 비슷 — 편의성으로 결정"이라고 말한다.
- 관광 패스(입장권 포함)는 입장료를 `trips`에 `operator: "attraction"`으로 넣어 같이 계산한다.
