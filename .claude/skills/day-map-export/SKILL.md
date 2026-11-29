---
name: day-map-export
description: 완성된 동선을 여행 중 휴대폰에서 바로 쓸 수 있는 지도로 내보낸다. Google 내 지도(My Maps)에 가져올 KML, 오프라인 지도 앱용 GeoJSON, 날짜별 "한 번 누르면 길찾기" 링크(Google·네이버·카카오·고덕·Apple 지도)를 만든다. "구글맵에 저장하고 싶어", "내 지도로 만들어줘", "오프라인 지도", "링크로 줘", "KML", "my maps" 같은 요청이나 route-guide-map 다음 단계로 쓴다.
---

# 날짜별 지도 내보내기 (Day Map Export)

`route-guide-map`이 만든 `planned.json`을 **현지에서 실제로 쓰는 지도 앱**으로 옮긴다.

## 1. 나라별 지도 앱 선택 (`--app`)

| 여행지 | 추천 앱 | 이유 |
|---|---|---|
| 한국 | `naver` 또는 `kakao` | Google 지도는 한국에서 도보·대중교통 길찾기가 제한적 |
| 중국 본토 | `amap` (고덕/高德) | Google 서비스 차단, 좌표계 차이(GCJ-02)로 위치가 수백 m 어긋날 수 있음 → 고덕에서 이름 검색으로 재확인 |
| 일본·동남아·유럽·미주 | `google` | 대중교통 데이터가 가장 충실 |
| iPhone 사용자 선호 | `apple` | — |

전체 경로 링크는 항상 Google 형식으로도 만든다(경유지 9곳 제한 → 자동으로 나눔).

## 2. 실행

```bash
python3 .claude/skills/day-map-export/scripts/export_maps.py planned.json \
  --kml trip.kml --geojson trip.geojson --links links.md --app google
```

- `trip.kml`: 날짜별 폴더(=레이어), 방문 순서 번호, 시간·예산·경고 설명, 날짜별 색 경로선
- `trip.geojson`: Organic Maps, geojson.io, QGIS 등에서 열기
- `links.md`: 날짜별 전체 경로 링크 + 장소별 지도 앱 링크

## 3. 사용자에게 안내할 사용법

**Google 내 지도(My Maps)에 넣기**
1. google.com/mymaps → 새 지도 만들기 → 레이어의 "가져오기" → `trip.kml` 업로드
2. 휴대폰 Google 지도 앱 → 저장됨 → 지도 탭에서 열림

**오프라인 대비**
- Google 지도: 여행 지역을 "오프라인 지도 다운로드"
- Organic Maps / Maps.me: `trip.kml` 또는 `trip.geojson`을 파일로 열면 북마크로 가져와짐 (데이터 없이 도보 길찾기 가능)

**링크 쓰는 법**: `links.md`를 메모 앱이나 메신저 "나에게 보내기"에 붙여두고 그날 아침 "전체 경로"를 누른다.

## 4. 원칙

- 좌표 없는 장소는 내보내지 않는다(`route-guide-map`에서 이미 제외됨) — 결과에 빠진 장소를 사용자에게 알려준다.
- 파일을 만들면 사용자에게 파일로 전달한다(SendUserFile 등).
