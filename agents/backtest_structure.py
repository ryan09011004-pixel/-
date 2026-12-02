"""'시장 구조 돌파(Break of Structure)' 진입 규칙 검증(Umar Punjabi 영상 등). 무료 Yahoo, 모델 호출 없음. 결과는 R 배수.

사용: python backtest_structure.py NVDA --pool AAPL MSFT AMZN GOOGL META TSLA AVGO AMD ORCL
규칙(영상 설명을 기계적으로 옮긴 것):
- 구조 = 확정 피벗(좌우 5봉)의 직전 고점·저점. 상승 구조 = 직전 두 저점과 두 고점이 모두 높아짐(HH/HL), 하락 구조 = 모두 낮아짐.
- 상승 BOS: 종가가 직전 확정 고점을 처음 넘음 -> 매수. 하락 BOS: 종가가 직전 확정 저점을 처음 이탈 -> 매도.
- 손절 = 직전 확정 반대 스윙(매수는 직전 저점, 매도는 직전 고점) 바깥 0.1 ATR, 목표 = 2R(영상의 1:2). 최대 보유 40봉.
- 분류: 추세 방향 돌파(상승 구조 중 상승 BOS, 하락 구조 중 하락 BOS) vs 추세 전환 돌파(반대 구조 중의 BOS).
- 기준선: 같은 방향의 모든 봉에서 ATR 기반(손절 1.5 ATR, 목표 3 ATR=2R). 방향 비율을 맞춰 비교, 비용 왕복 0.10% 반영.
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chart  # noqa: E402
from backtest_chart import atr  # noqa: E402
from backtest_trendlines import Acc, matched_baseline, p_vs_matched, sim  # noqa: E402

WINDOW = 5


def run(o, h, l, c):
    a = atr(h, l, c)
    pv = chart.find_pivots(h, l, WINDOW)
    acc = {k: Acc() for k in ("bos_all", "bos_trend", "bos_reversal", "base_long", "base_short")}
    n = len(c)
    last = {"u": -99, "d": -99}
    for t in range(60, n - 45):
        A = a[t]
        if not A or math.isnan(A):
            continue
        acc["base_long"].add(sim(h, l, c, t, +1, c[t] - 1.5 * A, c[t] + 3 * A), c[t], +1)
        acc["base_short"].add(sim(h, l, c, t, -1, c[t] + 1.5 * A, c[t] - 3 * A), c[t], -1)
        hi = [p for p in pv if p.kind == "high" and p.index + WINDOW <= t][-2:]
        lo = [p for p in pv if p.kind == "low" and p.index + WINDOW <= t][-2:]
        if len(hi) < 2 or len(lo) < 2:
            continue
        up_struct = hi[1].price > hi[0].price and lo[1].price > lo[0].price
        dn_struct = hi[1].price < hi[0].price and lo[1].price < lo[0].price
        if c[t] > hi[1].price and c[t - 1] <= hi[1].price and t - last["u"] >= 5:  # 상승 BOS
            stop = lo[1].price - 0.1 * A
            if 0.3 * A <= c[t] - stop <= 6 * A:
                res = sim(h, l, c, t, +1, stop, c[t] + 2 * (c[t] - stop), hold=40)
                acc["bos_all"].add(res, c[t], +1)
                (acc["bos_trend"] if up_struct else acc["bos_reversal"] if dn_struct else None) and None
                if up_struct:
                    acc["bos_trend"].add(res, c[t], +1)
                elif dn_struct:
                    acc["bos_reversal"].add(res, c[t], +1)
                last["u"] = t
        if c[t] < lo[1].price and c[t - 1] >= lo[1].price and t - last["d"] >= 5:  # 하락 BOS
            stop = hi[1].price + 0.1 * A
            if 0.3 * A <= stop - c[t] <= 6 * A:
                res = sim(h, l, c, t, -1, stop, c[t] - 2 * (stop - c[t]), hold=40)
                acc["bos_all"].add(res, c[t], -1)
                if dn_struct:
                    acc["bos_trend"].add(res, c[t], -1)
                elif up_struct:
                    acc["bos_reversal"].add(res, c[t], -1)
                last["d"] = t
    return acc


def merge(accs):
    out = {k: Acc() for k in accs[0]}
    for d in accs:
        for k, v in d.items():
            out[k].r += v.r
            out[k].rr += v.rr
            out[k].dirs += v.dirs
    return out


def table(label, acc):
    rows = [f"### {label}", "| 진입 | 거래 수 | 승률 | 평균 계획 RR | 평균 R(비용 반영, 95% 구간) | 방향 맞춘 기준선 R | p값 |", "|---|---|---|---|---|---|---|"]
    for k, name in (("bos_all", "구조 돌파 전체"), ("bos_trend", "추세 방향 돌파(상승 구조에서 상승 BOS 등)"), ("bos_reversal", "추세 전환 돌파(반대 구조에서의 BOS)")):
        g = acc[k]
        if not g.n:
            rows.append(f"| {name} | 0 | - | - | - | - | - |")
            continue
        lo, hi = g.ci()
        bm = matched_baseline(g, acc["base_long"], acc["base_short"])
        rows.append(f"| {name} | {g.n} | {g.win * 100:.0f}% | {np.mean(g.rr):.2f} | {g.mean:+.2f} ({lo:+.2f}~{hi:+.2f}) | {bm:+.2f} | {p_vs_matched(g, bm):.2f} |")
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
        cut = max(0, len(c) - 756 - 60)
        res.append(run(o[cut:], h[cut:], l[cut:], c[cut:]))
    print(table(f"{a.ticker.upper()} 최근 3년", res[0]))
    if a.pool:
        print()
        print(table(f"합친 표본({len(res)}종목) 최근 3년", merge(res)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
