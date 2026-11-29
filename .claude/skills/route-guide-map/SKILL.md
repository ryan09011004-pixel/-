---
name: route-guide-map
description: 맛집·관광지·숙소의 위치와 이동시간을 고려해 하루 동선을 최적화하고, 날짜별 색깔 경로가 그려진 인터랙티브 가이드맵(HTML)과 시간표를 만든다. 휴무일·영업시간 충돌과 고정 예약 시간 지각도 경고한다. "가이드맵 만들어줘", "동선 짜줘", "지도에 표시해줘", "이동시간 고려해서 순서 정해줘", "route map" 같은 요청에 쓴다.
---

# 동선 최적화 가이드맵 (Route Guide Map)

여러 장소를 **이동시간이 가장 짧은 순서**로 정리하고, 결과를 지도로 보여준다.

## 1. 입력 JSON 만들기

`local-food-finder` / `food-crawl-planner`가 만든 가게 JSON과 관광지를 날짜별로 모은다.

```json
{
  "hotel": {"name": "숙소", "lat": 33.5902, "lng": 130.4207, "category": "hotel"},
  "travel": {"mode": "transit", "walk_max_km": 1.2},
  "days": [
    {"day": 1, "date": "2026-11-30", "title": "하카타·텐진", "start_time": "09:30",
     "places": [
       {"name": "라멘집 A", "category": "food", "lat": 33.59, "lng": 130.41,
        "fixed": true, "time": "11:30", "stay_min": 40, "queue_min": 20,
        "hours": "11:00-15:00,18:00-23:00", "closed": ["Wed"]},
       {"name": "신사 B", "category": "sight", "lat": 33.595, "lng": 130.41, "stay_min": 45}
     ]}
  ]
}
```

- **좌표는 반드시 검색으로 확인**한다(지도 검색 결과, 공식 사이트). 모르면 `lat`/`lng`를 빼면 스크립트가 "좌표 없어 제외"로 표시한다. 추측 좌표 금지.
- `fixed: true` + `time`: 예약·오픈런 등 시간이 정해진 곳. 순서를 고정하는 앵커가 된다. **끼니 식당은 fixed로 두는 것을 권장** (안 그러면 거리만 보고 점심 집이 저녁 뒤로 갈 수 있음).
- `fixed`가 아닌 곳: 앵커 사이에서 추가 이동거리가 최소가 되는 위치에 삽입 후 2-opt로 정리.
- `optimize: false`인 날은 입력 순서 그대로.
- `start_point` / `end_point`로 그날 출발·도착(예: 체크아웃 후 역)을 숙소 대신 지정 가능.
- `category`: food, cafe, sight, shop, hotel, station, night (아이콘에 사용)

## 2. 실행

```bash
python3 .claude/skills/route-guide-map/scripts/plan_route.py trip.json \
  --out planned.json --html guide_map.html --md schedule.md --title "후쿠오카 가이드맵"
```

- `schedule.md`: 날짜별 도착/출발 시각, 구간별 이동수단·분·km, 구간별 Google 지도 경로 링크, 경고.
- `guide_map.html`: Leaflet + OpenStreetMap 지도. 날짜별 색 경로, 방문 순서 번호, 팝업(시간·예산·경고·경로 링크), 날짜 토글 버튼. 휴대폰에서도 열린다.
- `planned.json`: `day-map-export`와 `travel-itinerary-builder`가 읽는 결과.

## 3. 이동시간 추정 방식 (사용자에게 알려줄 것)

- 직선거리 × 1.3(우회 계수)
- 1.2km 이하는 도보(시속 4.5km), 그 이상은 대중교통(대기·환승 12분 + 시속 25km) 또는 `mode: "drive"`면 차량
- **추정치**이므로 중요한 구간(예약 시간 직전, 기차 시간)은 표의 경로 링크나 지도 검색으로 실제 시간을 확인하고, 필요하면 `travel` 값을 도시 사정에 맞게 바꾼다 (예: 도쿄 전철 `transit_kmh: 30`, 방콕 교통체증 `drive_kmh: 15`).

## 4. 결과 검토 체크리스트

- 경고(⚠)가 있으면 그대로 두지 말고 해결안 제시: 날짜 교환, 플랜 B 가게로 교체, 시작 시각 조정
- 하루 총 이동이 3시간을 넘으면 장소를 줄이거나 지역별로 날짜를 다시 나누자고 제안
- 같은 동네 장소가 여러 날에 흩어져 있으면 한 날로 모으자고 제안 (지역 클러스터링)
- 지도를 사용자에게 보여줄 때는 HTML 파일을 전달하거나 아티팩트로 게시한다

## 5. 원칙

- 지도 타일은 OpenStreetMap을 쓰므로 출처 표기(attribution)를 지우지 않는다.
- 중국 본토에서는 Google 경로 링크가 안 열릴 수 있으니 `day-map-export`의 고덕(Amap) 링크를 함께 준다.
