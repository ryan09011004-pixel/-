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


PAT = (("hammer", +1, "해머(하락 뒤 긴 아래꼬리 작은 몸통) -> 상승"), ("hanging", -1, "교수형(상승 뒤 같은 모양) -> 하락"),
       ("shooting", -1, "슈팅스타(상승 뒤 긴 위꼬리) -> 하락"), ("invhammer", -1, "역해머(하락 뒤 긴 위꼬리) -> 영상 말: 좋지 않다(하락)"),
       ("dragonfly", +1, "잠자리 도지(하락 뒤) -> 상승"), ("gravestone", -1, "비석 도지(상승 뒤) -> 하락"),
       ("bull_engulf", +1, "상승 장악형(하락 뒤) -> 상승"), ("bear_engulf", -1, "하락 장악형(상승 뒤) -> 하락"),
       ("morning", +1, "샛별(큰 음봉, 작은 몸통, 양봉이 음봉 중간 위로) -> 상승"), ("evening", -1, "석별(큰 양봉, 작은 몸통, 음봉이 양봉 중간 아래로) -> 하락"),
       ("soldiers", +1, "적삼병(양봉 3개, 종가 상승) -> 상승 지속"), ("crows", -1, "흑삼병(음봉 3개, 종가 하락) -> 하락 지속"))


def run_patterns(o, h, l, c):
    """영상(Ross Cameron)의 캔들 패턴을 직전 추세(5봉 전 대비 2 ATR 이상 하락/상승)와 함께 검증. 반환: (패턴별 결과, 눌림 거래 R)."""
    from backtest_trendlines import Acc, sim

    a = atr(h, l, c)
    ev = {k: [] for k, _, _ in PAT}
    ev["base_up"], ev["base_dn"] = [], []
    acc = {"pullback": Acc(), "base_long": Acc()}
    n = len(c)
    for t in range(30, n - 45):
        A = a[t]
        if not A or math.isnan(A):
            continue
        ev["base_up"].append(outcome(h, l, c, a, t, c[t], up=True))
        ev["base_dn"].append(outcome(h, l, c, a, t, c[t], up=False))
        acc["base_long"].add(sim(h, l, c, t, +1, c[t] - 1.5 * A, c[t] + 3 * A), c[t], +1)
        body, rng = abs(c[t] - o[t]), h[t] - l[t]
        if rng <= 0:
            continue
        lw, uw = min(o[t], c[t]) - l[t], h[t] - max(o[t], c[t])
        down = c[t - 1] - c[t - 6] < -2 * A
        up = c[t - 1] - c[t - 6] > 2 * A
        small_body = body > 0 and body <= 0.35 * rng
        lower_shape = small_body and lw >= 2 * body and uw <= 0.3 * body + 1e-12
        upper_shape = small_body and uw >= 2 * body and lw <= 0.3 * body + 1e-12
        def add(k, exp_up):
            ev[k].append(outcome(h, l, c, a, t, c[t], up=exp_up))
        if lower_shape and down:
            add("hammer", True)
        if lower_shape and up:
            add("hanging", False)
        if upper_shape and up:
            add("shooting", False)
        if upper_shape and down:
            add("invhammer", False)
        if body <= 0.1 * rng and lw >= 0.6 * rng and down:
            add("dragonfly", True)
        if body <= 0.1 * rng and uw >= 0.6 * rng and up:
            add("gravestone", False)
        if down and c[t - 1] < o[t - 1] and c[t] > o[t] and o[t] <= c[t - 1] and c[t] >= o[t - 1]:
            add("bull_engulf", True)
        if up and c[t - 1] > o[t - 1] and c[t] < o[t] and o[t] >= c[t - 1] and c[t] <= o[t - 1]:
            add("bear_engulf", False)
        b2, b1 = abs(c[t - 2] - o[t - 2]), abs(c[t - 1] - o[t - 1])
        if down and c[t - 2] < o[t - 2] and b2 >= A and b1 <= 0.3 * b2 and c[t] > o[t] and c[t] > (o[t - 2] + c[t - 2]) / 2:
            add("morning", True)
        if up and c[t - 2] > o[t - 2] and b2 >= A and b1 <= 0.3 * b2 and c[t] < o[t] and c[t] < (o[t - 2] + c[t - 2]) / 2:
            add("evening", False)
        g = [c[k] > o[k] for k in (t - 2, t - 1, t)]
        r = [c[k] < o[k] for k in (t - 2, t - 1, t)]
        if all(g) and c[t - 2] < c[t - 1] < c[t] and o[t - 1] > o[t - 2] and o[t] > o[t - 1]:
            add("soldiers", True)
        if all(r) and c[t - 2] > c[t - 1] > c[t] and o[t - 1] < o[t - 2] and o[t] < o[t - 1]:
            add("crows", False)
        # 영상의 거래: 눌림 뒤 첫 신고가 캔들 매수, 손절=눌림 저점, 목표=이전 고점 재시험
        w = slice(t - 10, t)
        i_hi = t - 10 + int(np.argmax(h[w]))
        if i_hi <= t - 3 and c[t] > o[t] and h[t] > h[t - 1] and c[t - 1] < o[t - 1]:
            pull_low = l[i_hi:t].min()
            tgt, stop = h[i_hi], pull_low - 0.1 * A
            if 0.3 * A <= c[t] - stop <= 6 * A and tgt - c[t] >= 0.5 * (c[t] - stop) and c[i_hi - 5] < c[i_hi] if i_hi >= 6 else False:
                acc["pullback"].add(sim(h, l, c, t, +1, stop, tgt), c[t], +1)
    return ev, acc


def pat_table(label, evs):
    def rate(vals):
        g = Group()
        for v in vals:
            g.add(v)
        return g
    base = {1: rate([x for e in evs for x in e["base_up"]]).rate, -1: rate([x for e in evs for x in e["base_dn"]]).rate}
    rows = [f"### {label}: 캔들 패턴 (직전 추세 문맥 포함)", "| 패턴 -> 기대 | 사건 수 | 적중률(95% 구간) | 같은 방향 기준선 | p값 |", "|---|---|---|---|---|"]
    for k, d, name in PAT:
        g = rate([x for e in evs for x in e[k]])
        if g.n < 5:
            rows.append(f"| {name} | {g.n} | - | - | - |")
            continue
        b = base[d]
        lo, hi = wilson(g)
        se = math.sqrt(b * (1 - b) / g.n)
        z = (g.rate - b) / se if se else 0.0
        p = 2 * (1 - 0.5 * (1 + math.erf(abs(z) / math.sqrt(2))))
        rows.append(f"| {name} | {g.n} | {g.rate * 100:.1f}% ({lo * 100:.0f}~{hi * 100:.0f}) | {b * 100:.1f}% | {p:.2f} |")
    return "\n".join(rows)


def pullback_table(label, accs):
    from backtest_trendlines import Acc
    m, bl = Acc(), Acc()
    for d in accs:
        m.r += d["pullback"].r
        m.rr += d["pullback"].rr
        m.dirs += d["pullback"].dirs
        bl.r += d["base_long"].r
    if not m.n:
        return f"### {label}: 눌림 뒤 첫 신고가 캔들 매수\n사건 없음"
    lo, hi = m.ci()
    from backtest_trendlines import p_vs_matched
    bm = bl.mean
    return f"### {label}: 눌림 뒤 첫 신고가 캔들 매수 (손절=눌림 저점, 목표=이전 고점)\n| 거래 수 | 승률 | 평균 계획 RR | 평균 R(비용 반영, 95% 구간) | 매수 기준선 R | p값 |\n|---|---|---|---|---|---|\n| {m.n} | {m.win * 100:.0f}% | {np.mean(m.rr):.2f} | {m.mean:+.2f} ({lo:+.2f}~{hi:+.2f}) | {bm:+.2f} | {p_vs_matched(m, bm):.2f} |"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("ticker")
    ap.add_argument("--pool", nargs="*", default=[])
    ap.add_argument("--patterns", action="store_true", help="Ross Cameron 캔들 패턴 12개와 눌림 거래 검증")
    a = ap.parse_args()
    res = []
    pres = []
    for t in [a.ticker.upper()] + [x.upper() for x in a.pool]:
        df = chart.load(t, 61)
        o, h, l, c = (df[k].to_numpy(float) for k in ("Open", "High", "Low", "Close"))
        cut = max(0, len(c) - 756 - 30)
        if a.patterns:
            pres.append(run_patterns(o[cut:], h[cut:], l[cut:], c[cut:]))
        else:
            res.append(run(o[cut:], h[cut:], l[cut:], c[cut:]))
    if a.patterns:
        print(pat_table(f"{a.ticker.upper()} 최근 3년", [pres[0][0]]))
        print()
        print(pullback_table(f"{a.ticker.upper()} 최근 3년", [pres[0][1]]))
        if a.pool:
            print()
            print(pat_table(f"합친 표본({len(pres)}종목) 최근 3년", [r[0] for r in pres]))
            print()
            print(pullback_table(f"합친 표본({len(pres)}종목) 최근 3년", [r[1] for r in pres]))
        return 0
    print(table(f"{a.ticker.upper()} 최근 3년", [res[0]]))
    if a.pool:
        print()
        print(table(f"합친 표본({len(res)}종목) 최근 3년", res))
    return 0


if __name__ == "__main__":
    sys.exit(main())
