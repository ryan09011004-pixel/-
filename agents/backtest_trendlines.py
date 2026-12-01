"""추세선 영상 전략을 '손절과 목표가가 있는 거래'로 검증한다(무료 Yahoo, 모델 호출 없음). 결과는 R(위험 1 단위) 배수.

사용: python backtest_trendlines.py NVDA --pool AAPL MSFT AMZN GOOGL META TSLA AVGO AMD ORCL
규칙(영상에서 말한 것을 기계적으로 옮긴 것, 결과를 보고 바꾸지 않음):
- 추세선: 확정 피벗 3~4개의 최소제곱선(접점 3개 이상). 상승 추세선(기울기>0)은 저점, 하락 추세선(<0)은 고점.
- 영상 5 바운스: 선 구역(0.25 ATR)에 닿고, 최근 5봉 안에 스토캐스틱(14,3,3 표준값)이 과매도(20)/과매수(80)를 벗어남. 손절=최근 5봉 저점/고점 바깥 0.1 ATR, 목표=2R.
- 영상 5 돌파: 종가가 선을 0.5 ATR 넘게 벗어남 + 직전 구조가 약해짐(높은 저점/낮은 고점). 손절=선 바깥 0.1 ATR, 목표=2R. 구조 조건이 없는 돌파와 비교.
- 영상 6 재시험: 돌파 봉(선을 0.25 ATR 벗어난 첫 봉)의 범위를 상자로 두고, 20봉 안에 가격이 상자로 돌아와 꼬리 거절(꼬리가 봉 범위의 50% 이상, 색 일치)이 나오면 진입.
  손절=상자 반대쪽 바깥 0.1 ATR, 목표=가장 최근 접점 가격. 즉시 진입(돌파 봉 종가, 같은 손절·목표)과 비교.
- 기준선: 모든 봉에서 ATR 기반(손절 1.5 ATR, 목표 3 ATR=2R) 같은 방향 거래. 무작위 가격이면 기대값이 0(비용 전)이다.
- 비용: 왕복 0.10%를 R로 환산해 뺀다. 보유 최대 20봉(재시험 40봉), 같은 봉에서 손절과 목표가 모두 닿으면 손절로 센다.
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

WINDOW, COST = 5, 0.0010


def stochastic(h, l, c, n=14, k_smooth=3):
    out = np.full(len(c), np.nan)
    raw = np.full(len(c), np.nan)
    for i in range(n - 1, len(c)):
        hh, ll = h[i - n + 1:i + 1].max(), l[i - n + 1:i + 1].min()
        raw[i] = 100 * (c[i] - ll) / (hh - ll) if hh > ll else 50.0
    for i in range(n - 1 + k_smooth - 1, len(c)):
        out[i] = raw[i - k_smooth + 1:i + 1].mean()
    return out


def sim(h, l, c, t, d, stop, target, hold=20):
    """진입 t봉 종가. d=+1 매수, -1 매도. 반환: (R 배수, 계획 RR) 또는 None."""
    entry = c[t]
    risk = (entry - stop) * d
    reward = (target - entry) * d
    if risk <= 0 or reward <= 0 or t + hold >= len(c):
        return None
    for k in range(t + 1, t + hold + 1):
        hit_stop = l[k] <= stop if d > 0 else h[k] >= stop
        hit_tgt = h[k] >= target if d > 0 else l[k] <= target
        if hit_stop:
            return (-1.0, reward / risk, risk)
        if hit_tgt:
            return (reward / risk, reward / risk, risk)
    return ((c[t + hold] - entry) * d / risk, reward / risk, risk)


def trail(h, l, c, pv, t, d, line, A, use_line, hold=60):
    """진입 t봉 종가. 초기 손절=선 바깥 0.1 ATR(선 없으면 1.5 ATR), 이후 확정 스윙 바깥으로 손절을 올리고(유리한 방향으로만),
    선을 쓰는 경우 종가가 선을 0.25 ATR 넘게 벗어나면 그 종가에 청산. 반환 (R, 1.0, risk) 또는 None."""
    n = len(c)
    entry = c[t]
    if t + hold >= n:
        return None
    ln0 = (line[0] * t + line[1]) if use_line else None
    stop = (ln0 - d * 0.1 * A) if use_line else entry - d * 1.5 * A
    risk = (entry - stop) * d
    if risk <= 0.2 * A or risk > 6 * A:
        return None
    for k in range(t + 1, t + hold + 1):
        for p in pv:  # k시점에 막 확정된 스윙
            if p.index + WINDOW == k and ((d > 0 and p.kind == "low") or (d < 0 and p.kind == "high")):
                cand = p.price - d * 0.1 * a_at(h, l, c, k)
                stop = max(stop, cand) if d > 0 else min(stop, cand)
        if (d > 0 and l[k] <= stop) or (d < 0 and h[k] >= stop):
            return ((stop - entry) * d / risk, 1.0, risk)
        if use_line:
            ln = line[0] * k + line[1]
            if (c[k] - ln) * d < -0.25 * a_at(h, l, c, k):
                return ((c[k] - entry) * d / risk, 1.0, risk)
    return ((c[t + hold] - entry) * d / risk, 1.0, risk)


_ATR_CACHE: dict = {}


def a_at(h, l, c, k):
    key = id(c)
    if key not in _ATR_CACHE or len(_ATR_CACHE[key]) != len(c):
        _ATR_CACHE.clear()
        _ATR_CACHE[key] = atr(h, l, c)
    v = _ATR_CACHE[key][k]
    return float(v) if v == v else 0.0


class Acc:
    def __init__(self):
        self.r, self.rr, self.dirs = [], [], []

    def add(self, res, entry_price, d=0):
        if res is None:
            return
        r, rr, risk = res
        self.r.append(r - COST * entry_price / risk)
        self.rr.append(rr)
        self.dirs.append(d)

    @property
    def n(self):
        return len(self.r)

    @property
    def mean(self):
        return float(np.mean(self.r)) if self.r else float("nan")

    def ci(self):
        if self.n < 3:
            return (float("nan"), float("nan"))
        se = float(np.std(self.r, ddof=1)) / math.sqrt(self.n)
        return (self.mean - 1.96 * se, self.mean + 1.96 * se)

    @property
    def win(self):
        return float(np.mean([x > 0 for x in self.r])) if self.r else float("nan")


def matched_baseline(g: Acc, long_base: Acc, short_base: Acc) -> float:
    """전략의 매수/매도 비율에 맞춘 기준선 평균 R."""
    if not g.n:
        return float("nan")
    share_long = sum(1 for x in g.dirs if x > 0) / g.n
    return share_long * long_base.mean + (1 - share_long) * short_base.mean


def p_vs_matched(g: Acc, base_mean: float) -> float:
    if g.n < 5 or math.isnan(base_mean):
        return float("nan")
    se = float(np.std(g.r, ddof=1)) / math.sqrt(g.n)
    if se == 0:
        return 1.0
    z = (g.mean - base_mean) / se
    return 2 * (1 - 0.5 * (1 + math.erf(abs(z) / math.sqrt(2))))


def welch_p(a: Acc, b: Acc) -> float:
    if a.n < 5 or b.n < 5:
        return float("nan")
    se = math.sqrt(np.var(a.r, ddof=1) / a.n + np.var(b.r, ddof=1) / b.n)
    if se == 0:
        return 1.0
    z = (a.mean - b.mean) / se
    return 2 * (1 - 0.5 * (1 + math.erf(abs(z) / math.sqrt(2))))


def lines_at(pv, t):
    """t 시점에 확정된 피벗으로 만든 (저점선, 고점선, 저점들, 고점들). 접점이 3개 미만이면 None."""
    lows = [p for p in pv if p.kind == "low" and p.index + WINDOW <= t][-4:]
    highs = [p for p in pv if p.kind == "high" and p.index + WINDOW <= t][-4:]
    def fit(ps):
        if len(ps) < 3:
            return None
        s, b = np.polyfit([p.index for p in ps], [p.price for p in ps], 1)
        return float(s), float(b)
    return fit(lows), fit(highs), lows, highs


def run(o, h, l, c, windows=(756,)) -> dict[str, Acc]:
    a = atr(h, l, c)
    K = stochastic(h, l, c)
    pv = chart.find_pivots(h, l, WINDOW)
    acc = {k: Acc() for k in ("v5_bounce", "v5_brk_struct", "v5_brk_any", "v6_retest", "v6_immediate", "v7_trail", "base_long", "base_short", "base_trail_long", "base_trail_short")}
    n = len(c)
    last = {k: -99 for k in ("bounce_l", "bounce_s", "brk_l", "brk_s", "tr_l", "tr_s")}
    for t in range(61, n - 45):
        if not a[t] or math.isnan(a[t]) or math.isnan(K[t]):
            continue
        A = a[t]
        res = sim(h, l, c, t, +1, c[t] - 1.5 * A, c[t] + 3 * A)
        acc["base_long"].add(res, c[t], +1)
        res = sim(h, l, c, t, -1, c[t] + 1.5 * A, c[t] - 3 * A)
        acc["base_short"].add(res, c[t], -1)
        lowline, highline, lows, highs = lines_at(pv, t)
        # --- 영상 5 바운스 ---
        if lowline and lowline[0] > 0 and t - last["bounce_l"] >= 5:
            ln = lowline[0] * t + lowline[1]
            crossed = any(K[k - 1] < 20 <= K[k] for k in range(t - 4, t + 1) if not math.isnan(K[k - 1]))
            if l[t] <= ln + 0.25 * A and c[t] >= ln - 0.25 * A and crossed:
                stop = l[t - 4:t + 1].min() - 0.1 * A
                acc["v5_bounce"].add(sim(h, l, c, t, +1, stop, c[t] + 2 * (c[t] - stop)), c[t], +1)
                last["bounce_l"] = t
        if highline and highline[0] < 0 and t - last["bounce_s"] >= 5:
            ln = highline[0] * t + highline[1]
            crossed = any(K[k - 1] > 80 >= K[k] for k in range(t - 4, t + 1) if not math.isnan(K[k - 1]))
            if h[t] >= ln - 0.25 * A and c[t] <= ln + 0.25 * A and crossed:
                stop = h[t - 4:t + 1].max() + 0.1 * A
                acc["v5_bounce"].add(sim(h, l, c, t, -1, stop, c[t] - 2 * (stop - c[t])), c[t], -1)
                last["bounce_s"] = t
        # --- 영상 5 돌파 / 영상 6 재시험 / 영상 7 바운스+추적 손절 ---
        for d, ln_def, pts in ((+1, highline, lows), (-1, lowline, highs)):
            key = "brk_l" if d > 0 else "brk_s"
            if not ln_def or len(pts) < 2:
                continue
            s_, b_ = ln_def
            if (d > 0 and s_ >= 0) or (d < 0 and s_ <= 0):  # 매수 돌파는 하락 추세선, 매도 이탈은 상승 추세선만
                continue
            if t - last[key] < 5:
                continue
            line_t, line_p = s_ * t + b_, s_ * (t - 1) + b_
            beyond, prev_beyond = (c[t] - line_t) * d, (c[t - 1] - line_p) * d
            if beyond > 0.5 * A and prev_beyond <= 0.5 * A:  # 영상 5: 선을 0.5 ATR 넘게 벗어난 첫 종가
                stop = line_t - d * 0.1 * A
                res = sim(h, l, c, t, d, stop, c[t] + d * 2 * abs(c[t] - stop))
                acc["v5_brk_any"].add(res, c[t], d)
                weak = (pts[-1].price > pts[-2].price) if d > 0 else (pts[-1].price < pts[-2].price)
                if weak:
                    acc["v5_brk_struct"].add(res, c[t], d)
                last[key] = t
            if beyond > 0.25 * A and prev_beyond <= 0.25 * A:  # 영상 6: 돌파 봉 상자 -> 재시험 거절
                box_lo, box_hi = l[t], h[t]
                target = pts[-1].price
                stop = (box_lo - 0.1 * A) if d > 0 else (box_hi + 0.1 * A)
                acc["v6_immediate"].add(sim(h, l, c, t, d, stop, target, hold=40), c[t], d)
                for k in range(t + 1, min(t + 21, n - 41)):
                    rng = h[k] - l[k]
                    if rng <= 0:
                        continue
                    if d > 0:
                        ok = l[k] <= box_hi and (min(o[k], c[k]) - l[k]) >= 0.5 * rng and c[k] > o[k]
                    else:
                        ok = h[k] >= box_lo and (h[k] - max(o[k], c[k])) >= 0.5 * rng and c[k] < o[k]
                    if ok:
                        acc["v6_retest"].add(sim(h, l, c, k, d, stop, target, hold=40), c[k], d)
                        break
                last[key] = t
        # 영상 7: 추세선 바운스 진입, 선 반대쪽 손절을 확정 스윙을 따라 올리고, 종가가 선을 이탈하면 청산
        for d, ln_def in ((+1, lowline), (-1, highline)):
            key = "tr_l" if d > 0 else "tr_s"
            if not ln_def or t - last.setdefault(key, -99) < 5:
                continue
            s_, b_ = ln_def
            if (d > 0 and s_ <= 0) or (d < 0 and s_ >= 0):
                continue
            ln = s_ * t + b_
            touched = (l[t] <= ln + 0.25 * A and c[t] >= ln - 0.25 * A) if d > 0 else (h[t] >= ln - 0.25 * A and c[t] <= ln + 0.25 * A)
            if touched:
                acc["v7_trail"].add(trail(h, l, c, pv, t, d, ln_def, A, use_line=True), c[t], d)
                last[key] = t
        if t % 3 == 0:  # 기준선(같은 관리, 선 없이 아무 봉): 3봉마다 표본
            acc["base_trail_long"].add(trail(h, l, c, pv, t, +1, None, A, use_line=False), c[t], +1)
            acc["base_trail_short"].add(trail(h, l, c, pv, t, -1, None, A, use_line=False), c[t], -1)
    return acc


def merge(accs: list[dict[str, Acc]]) -> dict[str, Acc]:
    out = {k: Acc() for k in accs[0]}
    for d in accs:
        for k, v in d.items():
            out[k].r += v.r
            out[k].rr += v.rr
            out[k].dirs += v.dirs
    return out


def table(label: str, acc: dict[str, Acc]) -> str:
    rows = [f"### {label}", "| 전략 | 거래 수 | 승률 | 평균 계획 RR | 평균 R(비용 반영, 95% 구간) | 방향 맞춘 기준선 R | p값 |", "|---|---|---|---|---|---|---|"]
    for k, name in (("v5_bounce", "영상 5 바운스 + 스토캐스틱"), ("v5_brk_struct", "영상 5 돌파 + 구조 약화"), ("v5_brk_any", "영상 5 돌파(구조 조건 없음)"), ("v6_retest", "영상 6 재시험 거절 진입"), ("v6_immediate", "영상 6 즉시 진입(영상이 하지 말라는 방식)"), ("v7_trail", "영상 7 바운스 + 스윙 따라 손절 올리기, 선 이탈 시 청산"), ("base_long", "기준선 매수(ATR 2R)"), ("base_short", "기준선 매도(ATR 2R)"), ("base_trail_long", "기준선 매수(같은 추적 손절, 선 없음)"), ("base_trail_short", "기준선 매도(같은 추적 손절, 선 없음)")):
        g = acc[k]
        if not g.n:
            rows.append(f"| {name} | 0 | - | - | - | - | - |")
            continue
        lo, hi = g.ci()
        if k.startswith("base"):
            bm, p = "-", "-"
        else:
            bl, bs = (acc["base_trail_long"], acc["base_trail_short"]) if k == "v7_trail" else (acc["base_long"], acc["base_short"])
            m = matched_baseline(g, bl, bs)
            bm, p = f"{m:+.2f}", f"{p_vs_matched(g, m):.2f}"
        rows.append(f"| {name} | {g.n} | {g.win * 100:.0f}% | {np.mean(g.rr):.2f} | {g.mean:+.2f} ({lo:+.2f}~{hi:+.2f}) | {bm} | {p} |")
    return "\n".join(rows)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("ticker")
    ap.add_argument("--pool", nargs="*", default=[])
    a = ap.parse_args()
    results = []
    for t in [a.ticker.upper()] + [x.upper() for x in a.pool]:
        df = chart.load(t, 61)
        o, h, l, c = (df[k].to_numpy(float) for k in ("Open", "High", "Low", "Close"))
        # 최근 3년만 사용(앞 60봉은 선·피벗 계산용 여유)
        cut = max(0, len(c) - 756 - 60)
        results.append(run(o[cut:], h[cut:], l[cut:], c[cut:]))
    print(table(f"{a.ticker.upper()} 최근 3년", results[0]))
    if a.pool:
        print()
        print(table(f"합친 표본({len(results)}종목) 최근 3년", merge(results)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
