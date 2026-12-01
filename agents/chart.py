"""주식 차트에 피보나치 되돌림·추세선(지지·저항)을 객관적 규칙으로 긋는 도구(무료 Yahoo Finance, matplotlib, 모델 호출 없음).

사용: python chart.py NVDA [--months 36] [--out nvda.png] [--no-fib] [--no-trend]
규칙(재현 가능, 설치된 fibonacci-trading·channel-trading 스킬의 원칙):
- 스윙은 좌우 N봉보다 높거나 낮은 '확인된 피벗'만 쓴다(마지막 N봉은 아직 미확인이라 제외).
- 피보나치는 가장 최근에 확인된 반대 방향 피벗 두 개 사이에 긋는다. 되돌림 좌표는 예측이 아니라 참고용 좌표다.
- 추세선은 최근 확인된 피벗 저점(지지)·고점(저항)에 최소제곱 직선을 맞추고, 접점 수와 적합도(R²)를 같이 보여 준다. 접점이 3개 미만이면 그리지 않는다.
"""
from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np

FIB_RETRACE = (0.0, 0.236, 0.382, 0.5, 0.618, 0.786, 1.0)
FIB_EXT = (1.272, 1.618)
MIN_TOUCHES = 3


@dataclass(frozen=True)
class Pivot:
    index: int
    price: float
    kind: str  # "high" | "low"


def find_pivots(high: np.ndarray, low: np.ndarray, window: int = 5) -> list[Pivot]:
    """좌우 window봉보다 높은(낮은) 봉을 피벗으로 확정. 마지막 window봉은 확인 전이라 제외."""
    h, l = np.asarray(high, float), np.asarray(low, float)
    out: list[Pivot] = []
    for i in range(window, len(h) - window):
        if h[i] == h[i - window : i + window + 1].max() and h[i] > h[i - window : i].max() - 1e-12 and np.argmax(h[i - window : i + window + 1]) == window:
            out.append(Pivot(i, float(h[i]), "high"))
        if l[i] == l[i - window : i + window + 1].min() and np.argmin(l[i - window : i + window + 1]) == window:
            out.append(Pivot(i, float(l[i]), "low"))
    return sorted(out, key=lambda p: p.index)


def last_swing(pivots: list[Pivot]) -> tuple[Pivot, Pivot] | None:
    """가장 최근에 확인된 서로 다른 종류의 피벗 두 개(앞 -> 뒤). 없으면 None."""
    for j in range(len(pivots) - 1, 0, -1):
        for i in range(j - 1, -1, -1):
            if pivots[i].kind != pivots[j].kind:
                return pivots[i], pivots[j]
    return None


def fib_levels(start: Pivot, end: Pivot) -> dict[str, float]:
    """start -> end 스윙의 되돌림(+연장) 좌표. 상승 스윙(저점->고점)이면 고점에서 내려오는 방향."""
    hi, lo = max(start.price, end.price), min(start.price, end.price)
    rng = hi - lo
    up = end.price >= start.price
    lv: dict[str, float] = {}
    for r in FIB_RETRACE:
        lv[f"{r * 100:.1f}%"] = round(hi - rng * r, 4) if up else round(lo + rng * r, 4)
    for r in FIB_EXT:
        lv[f"ext {r * 100:.1f}%"] = round(hi + rng * (r - 1), 4) if up else round(lo - rng * (r - 1), 4)
    return lv


def fit_trendline(pivots: list[Pivot], kind: str, n_recent: int = 4) -> dict | None:
    """최근 같은 종류 피벗 n_recent개에 직선을 맞춘다. 접점이 MIN_TOUCHES 미만이면 None."""
    pts = [p for p in pivots if p.kind == kind][-n_recent:]
    if len(pts) < MIN_TOUCHES:
        return None
    x = np.array([p.index for p in pts], float)
    y = np.array([p.price for p in pts], float)
    slope, intercept = np.polyfit(x, y, 1)
    pred = slope * x + intercept
    ss_res, ss_tot = float(((y - pred) ** 2).sum()), float(((y - y.mean()) ** 2).sum())
    r2 = 1.0 if ss_tot == 0 else 1 - ss_res / ss_tot
    return {"kind": kind, "slope": float(slope), "intercept": float(intercept), "touches": len(pts), "r2": round(r2, 3), "x0": int(x[0])}


def analyze(high, low, window: int = 5) -> dict:
    pv = find_pivots(high, low, window)
    sw = last_swing(pv)
    return {
        "pivots": pv,
        "swing": sw,
        "fib": fib_levels(*sw) if sw else None,
        "support": fit_trendline(pv, "low"),
        "resistance": fit_trendline(pv, "high"),
    }


def line_value(tl: dict, index: int) -> float:
    return tl["slope"] * index + tl["intercept"]


def draw_chart(dates, o, h, l, c, res: dict, title: str, out: Path) -> Path:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    # 한글이 나오는 글꼴을 순서대로 시도(없으면 기본 글꼴, 글자가 네모로 보일 수 있음)
    plt.rcParams["font.family"] = ["WenQuanYi Zen Hei", "NanumGothic", "Noto Sans CJK KR", "Malgun Gothic", "AppleGothic", "DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False

    n = len(c)
    fig, ax = plt.subplots(figsize=(11, 6), dpi=130)
    up, dn = "#1a7f4b", "#c43c3c"
    for i in range(n):
        col = up if c[i] >= o[i] else dn
        ax.vlines(i, l[i], h[i], color=col, linewidth=0.8)
        ax.add_patch(plt.Rectangle((i - 0.3, min(o[i], c[i])), 0.6, max(abs(c[i] - o[i]), 1e-9), color=col))
    if res["fib"] and res["swing"]:
        a, b = res["swing"]
        palette = ["#7a7a7a", "#8c6bb1", "#3f7fbf", "#d08c1e", "#c43c3c", "#8c6bb1", "#7a7a7a"]
        for (name, price), colr in zip([(k, v) for k, v in res["fib"].items() if not k.startswith("ext")], palette):
            ax.axhline(price, color=colr, linestyle="--", linewidth=0.8, alpha=0.8)
            ax.text(n - 1, price, f" {name}  {price:,.2f}", va="center", fontsize=7, color=colr)
        ax.plot([a.index, b.index], [a.price, b.price], color="#444", linewidth=1.2, marker="o", markersize=4)
    for key, colr in (("support", "#1a7f4b"), ("resistance", "#c43c3c")):
        tl = res[key]
        if tl:
            xs = np.array([tl["x0"], n - 1])
            ax.plot(xs, tl["slope"] * xs + tl["intercept"], color=colr, linewidth=1.6, label=f'{"지지선" if key == "support" else "저항선"} (접점 {tl["touches"]}, R² {tl["r2"]})')
    for p in res["pivots"]:
        ax.plot(p.index, p.price, marker="v" if p.kind == "high" else "^", color="#222", markersize=3.5)
    step = max(1, n // 8)
    ax.set_xticks(range(0, n, step))
    ax.set_xticklabels([str(dates[i])[:10] for i in range(0, n, step)], rotation=30, fontsize=7)
    ax.set_xlim(-1, n + n * 0.12)
    ax.set_title(title, fontsize=11)
    ax.grid(alpha=0.2)
    if any(res[k] for k in ("support", "resistance")):
        ax.legend(fontsize=7, loc="upper left")
    fig.text(0.01, 0.005, "피벗=좌우 확인된 고·저점(▼▲). 피보나치와 추세선은 객관적 규칙으로 그은 참고 좌표이며 예측·목표가가 아닙니다.", fontsize=6.5, color="#555")
    fig.tight_layout(rect=(0, 0.02, 1, 1))
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out)
    plt.close(fig)
    return out


def load(ticker: str, months: int):
    import yfinance as yf

    df = yf.download(ticker, period=f"{max(months, 3)}mo", auto_adjust=True, progress=False)
    if getattr(df.columns, "nlevels", 1) == 2:
        df.columns = df.columns.get_level_values(0)
    return df.dropna()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("ticker")
    ap.add_argument("--months", type=int, default=36, help="기본 36개월(3년): 기간별 검증에서 가장 믿을 만했던 길이")
    ap.add_argument("--window", type=int, default=5)
    ap.add_argument("--out", default=None)
    ap.add_argument("--no-fib", action="store_true")
    ap.add_argument("--no-trend", action="store_true")
    a = ap.parse_args()
    df = load(a.ticker.upper(), a.months)
    if len(df) < 40:
        print("가격 데이터가 부족합니다(티커를 확인하세요).")
        return 1
    res = analyze(df["High"].to_numpy(), df["Low"].to_numpy(), a.window)
    if a.no_fib:
        res["fib"] = None
    if a.no_trend:
        res["support"] = res["resistance"] = None
    out = Path(a.out or f"{a.ticker.upper()}_chart.png")
    draw_chart(list(df.index), *(df[k].to_numpy() for k in ("Open", "High", "Low", "Close")), res, f"{a.ticker.upper()} 일봉 {a.months}개월 (Yahoo Finance)", out)
    last = float(df["Close"].iloc[-1])
    print(f"저장: {out}")
    if res["swing"]:
        s, e = res["swing"]
        print(f"스윙: {s.kind} {s.price:,.2f} -> {e.kind} {e.price:,.2f} ({len(df) - 1 - e.index}봉 전 확정)")
        print("피보나치 좌표(현재가 대비): " + ", ".join(f"{k} {v / last * 100 - 100:+.1f}%" for k, v in res["fib"].items() if not k.startswith("ext")))
    for k, name in (("support", "지지선"), ("resistance", "저항선")):
        tl = res[k]
        print(f"{name}: " + (f"접점 {tl['touches']}개, R² {tl['r2']}, 현재가 대비 {line_value(tl, len(df) - 1) / last * 100 - 100:+.1f}%" if tl else f"접점 {MIN_TOUCHES}개 미만이라 그리지 않음"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
