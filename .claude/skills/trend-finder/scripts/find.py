#!/usr/bin/env python3
"""Find popular/outlier YouTube videos by keyword using yt-dlp only (no API key)."""
import argparse, csv, json, statistics, subprocess, sys, time
from datetime import datetime, timedelta

def ytdlp(args):
    r = subprocess.run(["yt-dlp", *args], capture_output=True, text=True)
    return r.stdout, r.stderr

def search(q, n, shorts, cookies):
    url = f"ytsearch{n}:{q}" + (" #shorts" if shorts else "")
    a = ["-J", "--flat-playlist", "--skip-download", url]
    if cookies: a = ["--cookies-from-browser", cookies] + a
    out, err = ytdlp(a)
    if not out.strip():
        sys.exit("검색 실패(봇 차단/네트워크):\n" + err[-500:])
    return json.loads(out).get("entries", [])

def detail(vid, cookies):
    a = ["-J", "--skip-download", f"https://www.youtube.com/watch?v={vid}"]
    if cookies: a = ["--cookies-from-browser", cookies] + a
    out, _ = ytdlp(a)
    return json.loads(out) if out.strip() else None

def main():
    p = argparse.ArgumentParser()
    p.add_argument("query"); p.add_argument("--shorts", action="store_true")
    p.add_argument("--days", type=int, default=30); p.add_argument("--n", type=int, default=30)
    p.add_argument("--min-views", type=int, default=50000); p.add_argument("--cookies", default="")
    p.add_argument("--channel-median", action="store_true")
    a = p.parse_args()
    cutoff = datetime.utcnow() - timedelta(days=a.days)
    rows = []
    for e in search(a.query, a.n, a.shorts, a.cookies):
        d = detail(e["id"], a.cookies)
        if not d: continue
        up = datetime.strptime(d["upload_date"], "%Y%m%d")
        views = d.get("view_count") or 0
        if up < cutoff or views < a.min_views: continue
        days = max(1, (datetime.utcnow() - up).days)
        subs = d.get("channel_follower_count") or 0
        rows.append(dict(title=d["title"], channel=d.get("channel"), views=views, dur=d.get("duration"),
                         date=up.date().isoformat(), per_day=int(views / days),
                         x_subs=round(views / subs, 1) if subs else "", url=d["webpage_url"]))
        time.sleep(0.5)
    rows.sort(key=lambda r: r["per_day"], reverse=True)
    for r in rows: print(f'{r["per_day"]:>9}/day {r["views"]:>10} views x{r["x_subs"]!s:<6} {r["dur"]}s  {r["title"][:50]} | {r["channel"]} | {r["url"]}')
    fn = f'trend_{a.query.replace(" ", "_")}.csv'
    if rows:
        with open(fn, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)
        print("saved", fn)
    else: print("조건에 맞는 영상이 없습니다. --min-views/--days를 낮춰 보세요.")
main()
