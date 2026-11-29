#!/usr/bin/env python3
"""하루 동선 최적화 + 이동시간 추정 + Leaflet 가이드맵 HTML 생성.

사용법:
  python3 plan_route.py trip.json --out planned.json --html guide_map.html

입력 형식은 SKILL.md 참고. 표준 라이브러리만 사용한다.
이동시간은 직선거리 기반 추정치이므로, 결과의 Google 지도 링크로 실제 시간을 확인할 것.
"""
import argparse
import html
import json
import math
import urllib.parse

DAY_NAMES = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
COLORS = ["#e6194b", "#3cb44b", "#4363d8", "#f58231", "#911eb4",
          "#008080", "#9a6324", "#800000", "#000075", "#808000"]
CATEGORY_ICON = {"food": "🍜", "cafe": "☕", "sight": "📍", "shop": "🛍", "hotel": "🏨",
                 "station": "🚉", "night": "🌙"}


def haversine_km(a, b):
    r = 6371.0
    la1, lo1, la2, lo2 = map(math.radians, (a["lat"], a["lng"], b["lat"], b["lng"]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * r * math.asin(math.sqrt(h))


def travel(a, b, cfg):
    """(모드, 분, km) 추정."""
    km = haversine_km(a, b) * cfg["detour"]
    if km <= cfg["walk_max_km"]:
        return "walk", max(1, round(km / cfg["walk_kmh"] * 60)), km
    if cfg.get("mode") == "drive":
        return "drive", round(cfg["drive_overhead_min"] + km / cfg["drive_kmh"] * 60), km
    return "transit", round(cfg["transit_overhead_min"] + km / cfg["transit_kmh"] * 60), km


def hm(s):
    h, m = s.split(":")
    return int(h) * 60 + int(m)


def fmt(mins):
    mins = int(round(mins))
    return f"{mins // 60:02d}:{mins % 60:02d}"


def gmaps_dir(a, b, mode):
    tm = {"walk": "walking", "transit": "transit", "drive": "driving"}[mode]
    q = {"api": "1", "origin": f"{a['lat']},{a['lng']}", "destination": f"{b['lat']},{b['lng']}",
         "travelmode": tm}
    return "https://www.google.com/maps/dir/?" + urllib.parse.urlencode(q)


def route_len(seq):
    return sum(haversine_km(seq[i], seq[i + 1]) for i in range(len(seq) - 1))


def order_day(start, end, places, feasible=None):
    """fixed(시간 고정) 장소는 시간순 앵커로 두고, 나머지는 '시간 위반 최소 → 추가거리 최소' 위치에 삽입 후 2-opt."""
    fixed = sorted([p for p in places if p.get("fixed") and p.get("time")], key=lambda p: hm(p["time"]))
    fixed_ids = {id(p) for p in fixed}
    free = [p for p in places if id(p) not in fixed_ids]
    seq = [start] + fixed + [end]
    free.sort(key=lambda p: -haversine_km(start, p))
    for p in free:
        best_i, best_key = None, None
        for i in range(len(seq) - 1):
            add = haversine_km(seq[i], p) + haversine_km(p, seq[i + 1]) - haversine_km(seq[i], seq[i + 1])
            cand = seq[:i + 1] + [p] + seq[i + 1:]
            key = (feasible(cand) if feasible else 0, add)
            if best_key is None or key < best_key:
                best_i, best_key = i, key
        seq.insert(best_i + 1, p)
    anchors = [i for i, p in enumerate(seq) if i == 0 or i == len(seq) - 1 or id(p) in fixed_ids]
    def score(q):
        return ((feasible(q) if feasible else 0), route_len(q))
    improved = True
    while improved:
        improved = False
        for a_i in range(len(anchors) - 1):
            lo, hi = anchors[a_i] + 1, anchors[a_i + 1] - 1
            for i in range(lo, hi):
                for j in range(i + 1, hi + 1):
                    new = seq[:i] + seq[i:j + 1][::-1] + seq[j + 1:]
                    if score(new) < tuple((score(seq)[0], score(seq)[1] - 1e-9)):
                        seq, improved = new, True
    return seq


DEFAULT_HOURS = {"sight": "09:00-18:00", "cafe": "09:00-20:00", "shop": "10:00-20:00"}


def check_hours(p, arrive, weekday):
    warns = []
    if weekday and weekday in p.get("closed", []):
        warns.append(f"{weekday} 휴무")
    hrs = p.get("hours")
    if not hrs and p.get("category") in DEFAULT_HOURS:
        if not (hm(DEFAULT_HOURS[p["category"]].split("-")[0]) <= arrive % 1440 <= hm(DEFAULT_HOURS[p["category"]].split("-")[1])):
            warns.append(f"도착 {fmt(arrive)} — 일반적인 {p['category']} 운영시간({DEFAULT_HOURS[p['category']]}) 밖일 수 있음")
        return warns
    if hrs and "-" in hrs:
        for rng in hrs.split(","):
            o, c = rng.strip().split("-")
            if hm(o) <= arrive % 1440 <= hm(c):
                break
        else:
            warns.append(f"도착 {fmt(arrive)} — 영업시간({hrs}) 외")
    return warns


def simulate(seq, start_time, cfg, weekday):
    t = hm(start_time)
    rows, legs = [], []
    end = seq[-1]
    for i in range(1, len(seq)):
        a, b = seq[i - 1], seq[i]
        mode, mins, km = travel(a, b, cfg)
        t += mins
        legs.append({"from": a["name"], "to": b["name"], "mode": mode, "min": mins,
                     "km": round(km, 2), "gmaps": gmaps_dir(a, b, mode)})
        warns = []
        if b.get("fixed") and b.get("time"):
            target = hm(b["time"])
            if t > target:
                warns.append(f"고정 시각 {b['time']}보다 {t - target}분 늦게 도착")
            else:
                t = target
        arrive = t
        is_end = i == len(seq) - 1
        if not is_end:
            warns += check_hours(b, arrive, weekday)
            t += b.get("queue_min", 0) + b.get("stay_min", 60)
        rows.append({**b, "arrive": fmt(arrive), "leave": fmt(t), "leg": legs[-1],
                     "warnings": warns, "is_end": is_end})
    return rows, legs, t


def plan(data, cfg):
    import datetime
    hotel = data.get("hotel")
    out_days = []
    for d in data["days"]:
        start = d.get("start_point") or hotel
        end = d.get("end_point") or hotel or start
        if end is start:
            end = dict(start)
        places = [p for p in d["places"] if p.get("lat") is not None and p.get("lng") is not None]
        skipped = [p["name"] for p in d["places"] if p.get("lat") is None or p.get("lng") is None]
        weekday = DAY_NAMES[datetime.date.fromisoformat(d["date"]).weekday()] if d.get("date") else None
        st = d.get("start_time", "09:00")

        def violations(q):
            # 휴무는 순서로 해결 안 되므로 제외하고, 지각/영업시간 위반만 센다
            rows, _, _ = simulate(q, st, cfg, weekday)
            return sum(1 for r in rows for w in r["warnings"] if "휴무" not in w)

        seq = order_day(start, end, places, violations) if d.get("optimize", True) else [start] + places + [end]
        rows, legs, t = simulate(seq, st, cfg, weekday)
        out_days.append({"day": d["day"], "date": d.get("date"), "weekday": weekday,
                         "title": d.get("title", ""), "start": start, "stops": rows,
                         "skipped_no_coords": skipped,
                         "total_move_min": sum(l["min"] for l in legs),
                         "end_time": fmt(t)})
    return {"hotel": hotel, "days": out_days, "assumptions": cfg}


def markdown(result):
    lines = []
    for d in result["days"]:
        head = f"### Day {d['day']}"
        if d["date"]:
            head += f" ({d['date']} {d['weekday']})"
        if d["title"]:
            head += f" — {d['title']}"
        lines += [head, "", "| 도착 | 출발 | 장소 | 이동 | 주의 |", "|---|---|---|---|---|"]
        for r in d["stops"]:
            icon = CATEGORY_ICON.get(r.get("category", ""), "")
            leg = r["leg"]
            mv = {"walk": "도보", "transit": "대중교통", "drive": "차량"}[leg["mode"]]
            lines.append(f"| {r['arrive']} | {r['leave']} | {icon} {r['name']} | {mv} {leg['min']}분 "
                         f"({leg['km']}km) [경로]({leg['gmaps']}) | {'; '.join(r['warnings']) or ''} |")
        lines.append("")
        lines.append(f"총 이동 {d['total_move_min']}분, 숙소 복귀 {d['end_time']}")
        if d["skipped_no_coords"]:
            lines.append(f"좌표 없어 제외: {', '.join(d['skipped_no_coords'])}")
        lines.append("")
    return "\n".join(lines)


def build_html(result, title):
    days_js = []
    for idx, d in enumerate(result["days"]):
        pts = [{"lat": d["start"]["lat"], "lng": d["start"]["lng"], "name": d["start"]["name"],
                "cat": "hotel", "info": "출발"}]
        line = [[d["start"]["lat"], d["start"]["lng"]]] + [[r["lat"], r["lng"]] for r in d["stops"]]
        for n, r in enumerate([r for r in d["stops"] if not r["is_end"]], 1):
            info = f"{r['arrive']}–{r['leave']}"
            if r.get("local_name"):
                info += f"<br>{html.escape(r['local_name'])}"
            if r.get("budget"):
                info += f"<br>예산 {html.escape(str(r['budget']))}"
            if r.get("note"):
                info += f"<br>{html.escape(r['note'])}"
            if r["warnings"]:
                info += "<br><b>⚠ " + html.escape("; ".join(r["warnings"])) + "</b>"
            info += f"<br><a href='{html.escape(r['leg']['gmaps'])}' target='_blank'>여기까지 경로</a>"
            pts.append({"lat": r["lat"], "lng": r["lng"], "name": r["name"], "cat": r.get("category", ""),
                        "info": info, "n": n})
        days_js.append({"label": f"Day {d['day']}" + (f" {d['title']}" if d["title"] else ""),
                        "color": COLORS[idx % len(COLORS)], "pts": pts, "line": line})
    payload = json.dumps({"days": days_js, "icons": CATEGORY_ICON}, ensure_ascii=False)
    return f"""<!doctype html>
<html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">
<style>
:root{{--bg:#fff;--fg:#1a1a1a;--panel:#f5f5f5}}
@media (prefers-color-scheme:dark){{:root{{--bg:#151515;--fg:#eee;--panel:#222}}}}
html,body{{margin:0;height:100%;background:var(--bg);color:var(--fg);font-family:system-ui,sans-serif}}
#bar{{padding:8px 12px;display:flex;gap:6px;flex-wrap:wrap;background:var(--panel)}}
#bar button{{border:0;border-radius:14px;padding:6px 12px;color:#fff;cursor:pointer;opacity:.45}}
#bar button.on{{opacity:1}}
#map{{height:calc(100% - 48px)}}
.num{{background:#fff;border:3px solid;border-radius:50%;width:24px;height:24px;line-height:20px;
text-align:center;font:bold 12px system-ui;color:#000}}
</style></head><body>
<div id="bar"></div><div id="map"></div>
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<script>
const D={payload};
const map=L.map('map');
L.tileLayer('https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png',{{maxZoom:19,
 attribution:'&copy; OpenStreetMap contributors'}}).addTo(map);
const groups=[],all=[];
D.days.forEach((d,i)=>{{
  const g=L.layerGroup();
  d.pts.forEach(p=>{{
    const lbl=p.n?p.n:(D.icons[p.cat]||'•');
    const ic=L.divIcon({{className:'',html:`<div class="num" style="border-color:${{d.color}}">${{lbl}}</div>`,iconSize:[24,24]}});
    L.marker([p.lat,p.lng],{{icon:ic}}).bindPopup(`<b>${{D.icons[p.cat]||''}} ${{p.name}}</b><br>${{p.info}}`).addTo(g);
    all.push([p.lat,p.lng]);
  }});
  L.polyline(d.line,{{color:d.color,weight:4,opacity:.8,dashArray:'6 6'}}).addTo(g);
  g.addTo(map); groups.push(g);
  const b=document.createElement('button'); b.textContent=d.label; b.style.background=d.color; b.className='on';
  b.onclick=()=>{{ if(map.hasLayer(g)){{map.removeLayer(g);b.className='';}} else {{g.addTo(map);b.className='on';}} }};
  document.getElementById('bar').appendChild(b);
}});
if(all.length) map.fitBounds(all,{{padding:[30,30]}});
</script></body></html>"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--out", help="결과 JSON 경로")
    ap.add_argument("--html", help="가이드맵 HTML 경로")
    ap.add_argument("--md", help="일정표 마크다운 경로 (없으면 화면 출력)")
    ap.add_argument("--title", default="여행 가이드맵")
    args = ap.parse_args()
    with open(args.file, encoding="utf-8") as f:
        data = json.load(f)
    cfg = {"detour": 1.3, "walk_max_km": 1.2, "walk_kmh": 4.5, "transit_kmh": 25,
           "transit_overhead_min": 12, "drive_kmh": 30, "drive_overhead_min": 8, "mode": "transit"}
    cfg.update(data.get("travel", {}))
    result = plan(data, cfg)
    md = markdown(result)
    if args.md:
        with open(args.md, "w", encoding="utf-8") as f:
            f.write(md)
    else:
        print(md)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
    if args.html:
        with open(args.html, "w", encoding="utf-8") as f:
            f.write(build_html(result, args.title))


if __name__ == "__main__":
    main()
