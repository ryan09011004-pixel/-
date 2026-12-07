#!/usr/bin/env python3
"""URL(or file) -> most-replayed segment -> 9:16 short with blurred background + title (+ optional .srt/.ass burn-in).
Needs a machine where yt-dlp can reach YouTube (your PC), or pass --file. Only use videos you own / have permission / CC BY (credit the source)."""
import argparse, json, os, subprocess, sys
FONT = os.environ.get("SHORT_FONT", "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc")

def peak_window(info, length):
    hm = info.get("heatmap") or []
    if not hm: return None
    best = max(hm, key=lambda s: s["value"]); mid = (best["start_time"] + best["end_time"]) / 2
    dur = info.get("duration") or hm[-1]["end_time"]
    start = max(0, min(mid - length * 0.4, dur - length)); return round(start, 2), best["value"]

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--url"); p.add_argument("--file"); p.add_argument("--start", type=float)
    p.add_argument("--len", type=float, default=30); p.add_argument("--title1", default=""); p.add_argument("--title2", default="")
    p.add_argument("--credit", default=""); p.add_argument("--subs", default=""); p.add_argument("--out", default="short.mp4")
    p.add_argument("--cookies", default="")
    a = p.parse_args()
    src, start = a.file, a.start
    if a.url:
        ck = ["--cookies-from-browser", a.cookies] if a.cookies else []
        info = json.loads(subprocess.run(["yt-dlp", *ck, "-J", "--skip-download", a.url], capture_output=True, text=True, check=True).stdout)
        if start is None:
            pw = peak_window(info, a.len)
            if not pw: sys.exit("다시보기(heatmap) 데이터가 없는 영상입니다. --start 로 직접 지정하세요.")
            start = pw[0]; print(f"가장 많이 다시 본 구간 기준 시작: {start}s (강도 {pw[1]:.2f})")
        src = "src_dl.mp4"
        subprocess.run(["yt-dlp", *ck, "-f", "bv*[height<=1080]+ba/b", "--merge-output-format", "mp4", "-o", src, a.url], check=True)
        a.title2 = a.title2 or info["title"][:18]
    start = start or 0
    esc = lambda s: s.replace("\\", "\\\\").replace(":", "\\:").replace("'", "’")
    dt = lambda t, y, size, col: f"drawtext=fontfile={FONT}:text='{esc(t)}':fontsize={size}:fontcolor={col}:borderw=3:bordercolor=black:x=(w-text_w)/2:y={y}"
    vf = ("[0:v]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:5,eq=brightness=-0.15[bg];"
          "[b]scale=1080:1180:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2+40[v0];[v0]" +
          ",".join(x for x in [dt(a.title1, 150, 84, "white") if a.title1 else "", dt(a.title2, 260, 84, "yellow") if a.title2 else "",
                               dt(a.credit, 1840, 36, "white") if a.credit else ""] if x) or "null")
    vf = vf.rstrip(",")
    if a.subs: vf += f",subtitles={a.subs}:force_style='FontName=WenQuanYi Zen Hei,FontSize=11,Outline=2,Alignment=2,MarginV=70'"
    vf = vf.replace("[v0]null", "[v0]null")
    subprocess.run(["ffmpeg", "-y", "-ss", str(start), "-t", str(a.len), "-i", src, "-filter_complex", vf, "-c:v", "libx264", "-crf", "20",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", a.out], check=True)
    print("saved", a.out)
main()
