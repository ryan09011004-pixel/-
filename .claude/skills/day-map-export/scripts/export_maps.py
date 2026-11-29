#!/usr/bin/env python3
"""planned.json(route-guide-map 결과) → Google My Maps용 KML, GeoJSON, 날짜별 지도 앱 링크.

사용법:
  python3 export_maps.py planned.json --kml trip.kml --geojson trip.geojson --links links.md [--app google|naver|kakao|amap|apple]

표준 라이브러리만 사용한다.
"""
import argparse
import json
import urllib.parse
from xml.sax.saxutils import escape

COLORS = ["ff4b19e6", "ff4bb43c", "ffd86343", "ff3182f5", "ffb41e91",
          "ff808000", "ff24639a", "ff000080", "ff750000", "ff008080"]  # KML aabbggrr


def stops(day):
    pts = [dict(day["start"], arrive="출발")]
    pts += [s for s in day["stops"]]
    return pts


def kml(result):
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<kml xmlns="http://www.opengis.net/kml/2.2"><Document><name>여행 가이드</name>']
    for i, d in enumerate(result["days"]):
        c = COLORS[i % len(COLORS)]
        out.append(f'<Style id="d{i}"><IconStyle><color>{c}</color></IconStyle>'
                   f'<LineStyle><color>{c}</color><width>4</width></LineStyle></Style>')
    for i, d in enumerate(result["days"]):
        title = f"Day {d['day']}" + (f" {d['date']}" if d.get("date") else "") + (f" {d['title']}" if d.get("title") else "")
        out.append(f"<Folder><name>{escape(title)}</name>")
        pts = stops(d)
        for n, p in enumerate(pts):
            if p.get("is_end"):
                continue
            desc = [f"{p.get('arrive', '')}–{p.get('leave', '')}".strip("–")]
            for k in ("local_name", "budget", "hours", "reservation", "note"):
                if p.get(k):
                    desc.append(f"{k}: {p[k]}")
            if p.get("warnings"):
                desc.append("⚠ " + "; ".join(p["warnings"]))
            label = f"{n}. {p['name']}" if n else p["name"]
            out.append(f"<Placemark><name>{escape(label)}</name><styleUrl>#d{i}</styleUrl>"
                       f"<description>{escape(' / '.join(desc))}</description>"
                       f"<Point><coordinates>{p['lng']},{p['lat']},0</coordinates></Point></Placemark>")
        coords = " ".join(f"{p['lng']},{p['lat']},0" for p in pts)
        out.append(f"<Placemark><name>{escape(title)} 경로</name><styleUrl>#d{i}</styleUrl>"
                   f"<LineString><tessellate>1</tessellate><coordinates>{coords}</coordinates></LineString></Placemark>")
        out.append("</Folder>")
    out.append("</Document></kml>")
    return "\n".join(out)


def geojson(result):
    feats = []
    for d in result["days"]:
        pts = stops(d)
        for n, p in enumerate(pts):
            if p.get("is_end"):
                continue
            props = {k: v for k, v in p.items() if k not in ("lat", "lng", "leg")}
            props.update(day=d["day"], order=n)
            feats.append({"type": "Feature", "properties": props,
                          "geometry": {"type": "Point", "coordinates": [p["lng"], p["lat"]]}})
        feats.append({"type": "Feature", "properties": {"day": d["day"], "kind": "route"},
                      "geometry": {"type": "LineString",
                                   "coordinates": [[p["lng"], p["lat"]] for p in pts]}})
    return {"type": "FeatureCollection", "features": feats}


def link_google(pts, mode):
    tm = {"walk": "walking", "drive": "driving"}.get(mode, "transit")
    q = {"api": "1", "origin": f"{pts[0]['lat']},{pts[0]['lng']}",
         "destination": f"{pts[-1]['lat']},{pts[-1]['lng']}", "travelmode": tm}
    mid = pts[1:-1]
    if mid:
        q["waypoints"] = "|".join(f"{p['lat']},{p['lng']}" for p in mid)
    return "https://www.google.com/maps/dir/?" + urllib.parse.urlencode(q)


def place_link(p, app):
    name = urllib.parse.quote(p["name"])
    if app == "naver":
        return f"https://map.naver.com/p/search/{name}"
    if app == "kakao":
        return f"https://map.kakao.com/link/map/{name},{p['lat']},{p['lng']}"
    if app == "amap":
        return f"https://uri.amap.com/marker?position={p['lng']},{p['lat']}&name={name}"
    if app == "apple":
        return f"https://maps.apple.com/?ll={p['lat']},{p['lng']}&q={name}"
    return f"https://www.google.com/maps/search/?api=1&query={p['lat']},{p['lng']}"


def links_md(result, app):
    lines = ["# 날짜별 지도 링크", ""]
    for d in result["days"]:
        pts = stops(d)
        lines.append(f"## Day {d['day']}" + (f" ({d['date']})" if d.get("date") else "") +
                     (f" {d['title']}" if d.get("title") else ""))
        # Google 경로 URL은 경유지 최대 9곳 → 나눠서 만든다
        chunk = 10
        i, part = 0, 1
        while i < len(pts) - 1:
            seg = pts[i:i + chunk + 1]
            mode = "walk" if all(s.get("leg", {}).get("mode") == "walk" for s in seg[1:] if s.get("leg")) else "transit"
            lines.append(f"- [Google 지도 전체 경로 {part}]({link_google(seg, mode)})")
            i += chunk
            part += 1
        for n, p in enumerate([s for s in d["stops"] if not s.get("is_end")], 1):
            lines.append(f"  {n}. [{p['name']}]({place_link(p, app)}) — {p.get('arrive', '')}")
        lines.append("")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--kml")
    ap.add_argument("--geojson")
    ap.add_argument("--links")
    ap.add_argument("--app", default="google", choices=["google", "naver", "kakao", "amap", "apple"])
    a = ap.parse_args()
    with open(a.file, encoding="utf-8") as f:
        result = json.load(f)
    if a.kml:
        with open(a.kml, "w", encoding="utf-8") as f:
            f.write(kml(result))
    if a.geojson:
        with open(a.geojson, "w", encoding="utf-8") as f:
            json.dump(geojson(result), f, ensure_ascii=False, indent=1)
    md = links_md(result, a.app)
    if a.links:
        with open(a.links, "w", encoding="utf-8") as f:
            f.write(md)
    else:
        print(md)


if __name__ == "__main__":
    main()
