"""캔들 읽기 영상(Wysetrade 등)의 '모멘텀 신호' 주장을 과거 데이터로 검증한다(무료 Yahoo, 모델 호출 없음).

사용: python backtest_candles.py NVDA --pool AAPL MSFT AMZN GOOGL META TSLA AVGO AMD ORCL
영상의 주장을 기계적으로 옮긴 것(결과를 보고 바꾸지 않음):
- 색 전환: 같은 색 캔들 N(=3)개 연속 뒤 반대 색 캔들 -> "모멘텀 손실, 반전 가능". 하락 뒤 양봉이면 상승, 상승 뒤 음봉이면 하락을 기대.
- 작아지는 캔들: 같은 색 캔들 3개의 몸통이 점점 작아짐 -> "모멘텀 손실, 반전 가능"(하락 중이면 상승 기대, 상승 중이면 하락 기대).
- 커지는 캔들: 같은 색 캔들 3개의 몸통이 점점 커짐 -> "모멘텀 증가, 추세 방향으로 거래"(상승이면 상승, 하락이면 하락 기대).
- 긴 꼬리 거절: 아래꼬리가 봉 범위의 60% 이상이면 상승, 위꼬리가 60% 이상이면 하락을 기대(영상: 다음 날 이어서 움직일 가능성).
- 평가: 신호 봉 종가 이후 10봉 안에 기대 방향 +1 ATR 먼저 vs -1 ATR 먼저. 기준선: 같은 방향의 아무 봉(방향 비율을 맞춰 비교). 몸통 = |종가-시가|.
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chart  # noqa: E402
from backtest_chart import Group, atr, outcome, wilson  # noqa: E402

KINDS = (("color_up", "색 전환: 음봉 3개 뒤 양봉 -> 상승 기대"), ("color_dn", "색 전환: 양봉 3개 뒤 음봉 -> 하락 기대"),
         ("shrink_dn", "작아지는 음봉 3개 -> 반전(상승) 기대"), ("shrink_up", "작아지는 양봉 3개 -> 반전(하락) 기대"),
         ("grow_up", "커지는 양봉 3개 -> 추세(상승) 지속 기대"), ("grow_dn", "커지는 음봉 3개 -> 추세(하락) 지속 기대"),
         ("wick_up", "긴 아래꼬리 캔들(꼬리가 범위의 60% 이상) -> 상승 기대"), ("wick_dn", "긴 위꼬리 캔들(꼬리가 범위의 60% 이상) -> 하락 기대"))
DIRS = {"color_up": +1, "color_dn": -1, "shrink_dn": +1, "shrink_up": -1, "grow_up": +1, "grow_dn": -1, "wick_up": +1, "wick_dn": -1}


def run(o, h, l, c):
    a = atr(h, l, c)
    body = np.abs(c - o)
    ev = {k: [] for k, _ in KINDS}
    ev["base_up"], ev["base_dn"] = [], []
    n = len(c)
    for t in range(30, n - 12):
        if not a[t] or math.isnan(a[t]):
            continue
        ev["base_up"].append(outcome(h, l, c, a, t, c[t], up=True))
        ev["base_dn"].append(outcome(h, l, c, a, t, c[t], up=False))
        red = [c[k] < o[k] for k in range(t - 3, t + 1)]
        green = [c[k] > o[k] for k in range(t - 3, t + 1)]
        if all(red[:3]) and green[3]:
            ev["color_up"].append(outcome(h, l, c, a, t, c[t], up=True))
        if all(green[:3]) and red[3]:
            ev["color_dn"].append(outcome(h, l, c, a, t, c[t], up=False))
        rng_t = h[t] - l[t]
        if rng_t > 0:
            if min(o[t], c[t]) - l[t] >= 0.6 * rng_t:  # 영상(Graystone): 아래로 밀렸다 되돌린 거절 캔들 -> 다음에 오른다
                ev["wick_up"].append(outcome(h, l, c, a, t, c[t], up=True))
            if h[t] - max(o[t], c[t]) >= 0.6 * rng_t:
                ev["wick_dn"].append(outcome(h, l, c, a, t, c[t], up=False))
        r3, g3 = all(red[1:]), all(green[1:])
        b3 = (body[t - 2], body[t - 1], body[t])
        if r3 and b3[0] > b3[1] > b3[2]:
            ev["shrink_dn"].append(outcome(h, l, c, a, t, c[t], up=True))
        if g3 and b3[0] > b3[1] > b3[2]:
            ev["shrink_up"].append(outcome(h, l, c, a, t, c[t], up=False))
        if g3 and b3[0] < b3[1] < b3[2]:
            ev["grow_up"].append(outcome(h, l, c, a, t, c[t], up=True))
        if r3 and b3[0] < b3[1] < b3[2]:
            ev["grow_dn"].append(outcome(h, l, c, a, t, c[t], up=False))
    return ev


def table(label, evs):
    def rate(vals):
        g = Group()
        for v in vals:
            g.add(v)
        return g
    base = {"up": rate([x for e in evs for x in e["base_up"]]).rate, "dn": rate([x for e in evs for x in e["base_dn"]]).rate}
    rows = [f"### {label}", "| 신호 | 사건 수 | 기대 방향 적중률(95% 구간) | 같은 방향 기준선 | p값 |", "|---|---|---|---|---|"]
    for k, name in KINDS:
        g = rate([x for e in evs for x in e[k]])
        if not g.n:
            rows.append(f"| {name} | 0 | - | - | - |")
            continue
        b = base["up" if DIRS[k] > 0 else "dn"]
        lo, hi = wilson(g)
        se = math.sqrt(b * (1 - b) / g.n)
        z = (g.rate - b) / se if se else 0.0
        p = 2 * (1 - 0.5 * (1 + math.erf(abs(z) / math.sqrt(2))))
        rows.append(f"| {name} | {g.n} | {g.rate * 100:.1f}% ({lo * 100:.0f}~{hi * 100:.0f}) | {b * 100:.1f}% | {p:.2f} |")
    return "\n".join(rows)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("ticker")
    ap.add_argument("--pool", nargs="*", default=[])
    a = ap.parse_args()
    res = []
    for t in [a.ticker.upper()] + [x.upper() for x in a.pool]:
        df = chart.load(t, 61)
        o, h, l, c = (df[k].to_numpy(float) for k in ("Open", "High", "Low", "Close"))
        cut = max(0, len(c) - 756 - 30)
        res.append(run(o[cut:], h[cut:], l[cut:], c[cut:]))
    print(table(f"{a.ticker.upper()} 최근 3년", [res[0]]))
    if a.pool:
        print()
        print(table(f"합친 표본({len(res)}종목) 최근 3년", res))
    return 0


if __name__ == "__main__":
    sys.exit(main())
