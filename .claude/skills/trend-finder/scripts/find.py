#!/usr/bin/env python3
"""Find popular/outlier YouTube videos by keyword.
Backends: YouTube Data API v3 if YOUTUBE_API_KEY is set (works from servers), else yt-dlp (needs a non-blocked IP or cookies).
--cc : only Creative Commons (CC BY, reuse allowed) videos."""
import argparse, csv, json, os, subprocess, sys, time, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone

KEY = os.environ.get("YOUTUBE_API_KEY", "")

def api(path, **p):
    p["key"] = KEY
    url = f"https://www.googleapis.com/youtube/v3/{path}?" + urllib.parse.urlencode(p)
    try:
        return json.load(urllib.request.urlopen(url, timeout=30))
    except urllib.error.HTTPError as e:
        sys.exit(f"YouTube API 오류 {e.code}: {e.read().decode()[:300]}")

def iso_secs(s):
    import re
    m = re.fullmatch(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", s or "")
    h, mi, se = (int(x or 0) for x in m.groups()) if m else (0, 0, 0)
    return h * 3600 + mi * 60 + se

def via_api(a, since):
    ids, tok = [], None
    while len(ids) < a.n:
        p = dict(part="snippet", q=a.query, type="video", order=a.order, maxResults=min(50, a.n - len(ids)),
                 publishedAfter=since.strftime("%Y-%m-%dT%H:%M:%SZ"))
        if a.shorts: p["videoDuration"] = "short"
        if a.cc: p["videoLicense"] = "creativeCommon"
        if a.region: p["regionCode"] = a.region
        if a.lang: p["relevanceLanguage"] = a.lang
        if tok: p["pageToken"] = tok
        r = api("search", **p); ids += [i["id"]["videoId"] for i in r.get("items", [])]
        tok = r.get("nextPageToken")
        if not tok: break
    rows = []
    for i in range(0, len(ids), 50):
        vs = api("videos", part="snippet,statistics,contentDetails,status", id=",".join(ids[i:i+50]))["items"]
        chs = {v["snippet"]["channelId"] for v in vs}
        subs = {c["id"]: int(c["statistics"].get("subscriberCount", 0)) for c in
                api("channels", part="statistics", id=",".join(chs))["items"]}
        for v in vs:
            rows.append(dict(id=v["id"], title=v["snippet"]["title"], channel=v["snippet"]["channelTitle"],
                             views=int(v["statistics"].get("viewCount", 0)), dur=iso_secs(v["contentDetails"]["duration"]),
                             date=v["snippet"]["publishedAt"][:10],
                             subs=subs.get(v["snippet"]["channelId"], 0),
                             license="CC BY" if v["status"].get("license") == "creativeCommon" else "표준 YouTube 라이선스"))
    return rows

def via_ytdlp(a, since):
    def run(args):
        if a.cookies: args = ["--cookies-from-browser", a.cookies] + args
        return subprocess.run(["yt-dlp", *args], capture_output=True, text=True)
    q = a.query + (" #shorts" if a.shorts else "")
    url = f"ytsearch{a.n}:{q}"
    if a.cc:  # YouTube search results page with Creative Commons filter
        url = "https://www.youtube.com/results?" + urllib.parse.urlencode({"search_query": q, "sp": "EgIwAQ=="})
    r = run(["-J", "--flat-playlist", "--skip-download", "--playlist-end", str(a.n), url])
    if not r.stdout.strip(): sys.exit("검색 실패(봇 차단/네트워크). YOUTUBE_API_KEY를 설정하거나 --cookies chrome 을 쓰세요.\n" + r.stderr[-400:])
    rows = []
    for e in json.loads(r.stdout).get("entries", []):
        d = run(["-J", "--skip-download", f"https://www.youtube.com/watch?v={e['id']}"])
        if not d.stdout.strip(): continue
        d = json.loads(d.stdout)
        if not d: continue
        lic = d.get("license") or ""
        if a.cc and "Creative Commons" not in lic: continue
        rows.append(dict(id=d["id"], title=d["title"], channel=d.get("channel"), views=d.get("view_count") or 0,
                         dur=d.get("duration"), date=datetime.strptime(d["upload_date"], "%Y%m%d").date().isoformat(),
                         subs=d.get("channel_follower_count") or 0, license="CC BY" if lic else "표준 YouTube 라이선스"))
        time.sleep(0.5)
    return rows

def main():
    p = argparse.ArgumentParser()
    p.add_argument("query"); p.add_argument("--shorts", action="store_true")
    p.add_argument("--cc", action="store_true", help="Creative Commons(CC BY) 영상만")
    p.add_argument("--days", type=int, default=30); p.add_argument("--n", type=int, default=30)
    p.add_argument("--min-views", type=int, default=50000); p.add_argument("--order", default="viewCount")
    p.add_argument("--region", default="KR"); p.add_argument("--lang", default="ko")
    p.add_argument("--cookies", default="")
    a = p.parse_args()
    since = datetime.now(timezone.utc) - timedelta(days=a.days)
    rows = via_api(a, since) if KEY else via_ytdlp(a, since)
    out = []
    for r in rows:
        if r["views"] < a.min_views: continue
        days = max(1, (datetime.now(timezone.utc).date() - datetime.fromisoformat(r["date"]).date()).days)
        r["per_day"] = r["views"] // days
        r["x_subs"] = round(r["views"] / r["subs"], 1) if r["subs"] else ""
        r["url"] = f"https://www.youtube.com/watch?v={r['id']}"; out.append(r)
    out.sort(key=lambda r: r["per_day"], reverse=True)
    for r in out:
        print(f'{r["per_day"]:>9}/day {r["views"]:>10} views x{r["x_subs"]!s:<6} {r["dur"]}s [{r["license"]}] {r["title"][:45]} | {r["channel"]} | {r["url"]}')
    if out:
        fn = f'trend_{a.query.replace(" ", "_")}.csv'
        with open(fn, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, out[0].keys()); w.writeheader(); w.writerows(out)
        print("saved", fn)
    else: print("조건에 맞는 영상이 없습니다. --min-views/--days를 낮춰 보세요.")
main()
