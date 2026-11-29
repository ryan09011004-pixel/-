# 여행 가이드

여행 준비를 도와주는 Claude Code 스킬 묶음입니다. **맛집 찾기**를 중심에 두고, 교통 패스와 동선 지도를 거쳐 여행 계획표 하나로 정리합니다.
스킬은 `.claude/skills/` 아래에 있으며, 이 저장소에서 Claude Code를 열면 자동으로 인식됩니다.

## 스킬 목록

### 🍜 현지 맛집 찾기 (3개, 핵심)
| 스킬 | 하는 일 |
|---|---|
| [`local-food-finder`](.claude/skills/local-food-finder/SKILL.md) | 나라별 현지인 플랫폼(타베로그, 다중뎬핑, 네이버지도, Wongnai, TheFork 등)과 미쉐린 빕구르망을 교차 확인해 맛집 후보를 찾고 100점 기준으로 점수화. 관광객 함정 필터 포함 |
| [`food-review-verifier`](.claude/skills/food-review-verifier/SKILL.md) | 가짜·광고 리뷰 신호, 최근 평가 하락, 폐업/휴무/브레이크타임, 예약·현금 전용 여부 검증 |
| [`food-crawl-planner`](.claude/skills/food-crawl-planner/SKILL.md) | 끼니·간식 슬롯 배치, 오픈런·대기시간·위장 간격 반영, 모든 끼니에 플랜 B |

### 🚆 교통 패스 (2개)
| 스킬 | 하는 일 |
|---|---|
| [`transit-pass-finder`](.claude/skills/transit-pass-finder/SKILL.md) | 교통카드, 도시 1일권, 광역 철도 패스(JR·Eurail·Swiss 등), 관광 패스, 공항 할인권까지 6종을 빠짐없이 조사 |
| [`pass-breakeven-calculator`](.claude/skills/pass-breakeven-calculator/SKILL.md) | 날짜별 요금을 합산해 패스 조합·개시일을 전부 시도하고 가장 싼 조합 계산 (`scripts/pass_breakeven.py`) |

### 🗺 가이드맵 (2개)
| 스킬 | 하는 일 |
|---|---|
| [`route-guide-map`](.claude/skills/route-guide-map/SKILL.md) | 예약 시간은 고정하고 나머지 장소는 이동거리·영업시간을 고려해 순서 최적화, 이동시간 추정, 휴무·지각 경고, 날짜별 색 경로 인터랙티브 지도 HTML 생성 (`scripts/plan_route.py`) |
| [`day-map-export`](.claude/skills/day-map-export/SKILL.md) | Google 내 지도용 KML, GeoJSON, 날짜별 길찾기 링크 (Google·네이버·카카오·고덕·Apple) 생성 (`scripts/export_maps.py`) |

### 📋 여행 계획표 (1개)
| 스킬 | 하는 일 |
|---|---|
| [`travel-itinerary-builder`](.claude/skills/travel-itinerary-builder/SKILL.md) | 위 스킬 결과를 모아 한눈에 보기, 출발 전 할 일, 날짜별 시간표, 맛집 리스트, 교통, 예산, 비상 정보를 담은 계획표 작성. 처음부터 계획할 때의 진입점 |

## 흐름

```
맛집 찾기 → 리뷰·영업 검증 → 끼니 배치 → 동선 지도 → 교통 패스 찾기 → 손익 계산 → 지도 내보내기 → 여행 계획표
```

## 사용 예

> 12월 2일부터 3박 4일 후쿠오카 가. 하카타역 근처 숙소고 맛집 위주로 여행 계획표 만들어줘

## 스크립트 직접 실행 (Python 3, 추가 설치 불필요)

```bash
# 교통 패스 손익 (예시 데이터의 가격은 가상)
python3 .claude/skills/pass-breakeven-calculator/scripts/pass_breakeven.py \
  .claude/skills/pass-breakeven-calculator/examples/sample_trips.json

# 동선 최적화 + 가이드맵
python3 .claude/skills/route-guide-map/scripts/plan_route.py \
  .claude/skills/route-guide-map/examples/sample_trip.json \
  --out planned.json --html guide_map.html --md schedule.md

# 지도 앱으로 내보내기
python3 .claude/skills/day-map-export/scripts/export_maps.py planned.json \
  --kml trip.kml --geojson trip.geojson --links links.md --app google
```

## 참고: 이미 있는 플러그인

claude.ai 플러그인 디렉터리에 함께 쓸 만한 것이 있습니다 (설치는 선택):
- **TVFoodMaps** — 음식 TV 프로그램에 나온 식당을 도시별로 찾기 (주로 미국)
- **Travel Vibes: Trip Itineraries** — 취향 기반 일정 생성

이동시간은 직선거리 기반 추정치이며 가격·평점·영업시간은 바뀝니다. 스킬들은 항상 확인 날짜와 출처를 함께 적도록 되어 있습니다.
