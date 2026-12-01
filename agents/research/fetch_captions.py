"""유튜브 영상의 자막(수동 자막 우선, 없으면 자동 자막)을 받아 텍스트로 저장한다. 무료, 키 없음.

반드시 **사용자 컴퓨터(집 IP)**에서 실행한다. 클라우드·데이터센터 IP는 유튜브가 막아 HTTP 429나 '봇 확인' 오류가 난다.
쿠키·프록시로 차단을 피하려고 하지 않는다.

사용:
  pip install --user yt-dlp
  python agents/research/fetch_captions.py https://www.youtube.com/watch?v=nYKpik-o8zI FB4F-6njl3E
  python agents/research/fetch_captions.py --file ids.txt          # 줄마다 링크 또는 11자 영상 ID
  옵션: --langs "en.*,ko"  --sleep 4  --out agents/research/transcripts
결과: <out>/<영상ID>.txt (저작권 때문에 .gitignore, 커밋하지 않는다)
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

OUT = Path(__file__).resolve().parent / "transcripts"
ID_RE = re.compile(r"(?:v=|youtu\.be/|shorts/|embed/|^)([\w-]{11})(?:[&?/#]|$)")
TS_RE = re.compile(r"^\d{1,2}:\d{2}(?::\d{2})?[.,]\d{3}\s+-->\s+")
TAG_RE = re.compile(r"<[^>]+>")
BLOCK_HINTS = ("429", "Sign in to confirm", "not a bot", "HTTP Error 403")


def video_id(s: str) -> str | None:
    m = ID_RE.search(s.strip())
    return m.group(1) if m else None


def vtt_to_text(vtt: str) -> str:
    """vtt를 줄글로: 헤더·타임스탬프·태그를 지우고, 자동 자막이 반복하는 줄을 합친다."""
    lines, prev = [], ""
    for raw in vtt.splitlines():
        s = raw.strip()
        if not s or s.startswith(("WEBVTT", "Kind:", "Language:", "NOTE")) or TS_RE.match(s) or s.isdigit():
            continue
        s = TAG_RE.sub("", s).replace("&nbsp;", " ").replace("&amp;", "&").strip()
        if s and s != prev:
            lines.append(s)
            prev = s
    text = " ".join(lines)
    return re.sub(r"\s+", " ", text).strip()


def pick_vtt(files: list[Path]) -> Path | None:
    """수동 자막(en.vtt 등)을 자동 자막(en-orig, en-US 등)보다 우선한다."""
    if not files:
        return None
    return sorted(files, key=lambda f: (f.stem.count("-") + f.stem.count("."), len(f.name)))[0]


def fetch(vid: str, langs: str, out_dir: Path) -> tuple[str, str]:
    """(상태, 메시지). 상태: ok / no_captions / blocked / error."""
    with tempfile.TemporaryDirectory() as d:
        cmd = [sys.executable, "-m", "yt_dlp", "--skip-download", "--write-subs", "--write-auto-subs", "--sub-langs", langs, "--sub-format", "vtt", "--no-warnings", "-o", f"{d}/%(id)s", f"https://www.youtube.com/watch?v={vid}"]
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
        err = (p.stderr or "") + (p.stdout or "")
        v = pick_vtt(list(Path(d).glob(f"{vid}*.vtt")))
        if v is None:
            if any(h in err for h in BLOCK_HINTS):
                return "blocked", "유튜브가 요청을 막았습니다(클라우드 IP이거나 요청이 너무 잦음)"
            return ("no_captions", "이 영상에는 받을 수 있는 자막이 없습니다") if p.returncode == 0 else ("error", err.strip().splitlines()[-1][:120] if err.strip() else "알 수 없는 오류")
        text = vtt_to_text(v.read_text(encoding="utf-8", errors="ignore"))
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / f"{vid}.txt").write_text(text, encoding="utf-8")
        return "ok", f"{len(text):,}자 ({v.name})"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("targets", nargs="*", help="유튜브 링크 또는 11자 영상 ID")
    ap.add_argument("--file", help="줄마다 링크 또는 ID가 든 파일")
    ap.add_argument("--langs", default="en.*,ko")
    ap.add_argument("--sleep", type=float, default=4.0, help="영상 사이 대기 초(429 방지)")
    ap.add_argument("--out", default=str(OUT))
    a = ap.parse_args()
    items = list(a.targets)
    if a.file:
        items += [l.strip() for l in Path(a.file).read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")]
    ids = []
    for s in items:
        v = video_id(s)
        if v and v not in ids:
            ids.append(v)
        elif not v:
            print(f"건너뜀(영상 ID를 못 찾음): {s}")
    if not ids:
        print(__doc__)
        return 2
    ok = blocked = 0
    for i, v in enumerate(ids, 1):
        status, msg = fetch(v, a.langs, Path(a.out))
        print(f"[{i}/{len(ids)}] {v}: {status} - {msg}")
        ok += status == "ok"
        blocked = blocked + 1 if status == "blocked" else 0
        if blocked >= 2:
            print("연속으로 막혔습니다. 이 컴퓨터/네트워크가 차단됐을 수 있어 중단합니다(우회하지 않습니다). 잠시 뒤 다시 하거나 다른 네트워크에서 실행하세요.")
            break
        if i < len(ids):
            time.sleep(a.sleep)
    print(f"완료: {ok}/{len(ids)}개 저장 -> {a.out}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
