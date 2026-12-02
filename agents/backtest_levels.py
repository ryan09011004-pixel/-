"""지지·저항 영상의 규칙을 과거 데이터로 검증한다(무료 Yahoo, 모델 호출 없음).

사용: python backtest_levels.py NVDA --pool AAPL MSFT AMZN GOOGL META TSLA AVGO AMD ORCL
영상(Brad Goh, Wysetrade)의 규칙을 기계적으로 옮긴 것(결과를 보고 바꾸지 않음):
- 레벨: 확정 피벗(좌우 5봉) 중 0.5 ATR 안에 모인 것을 한 레벨로 묶고, 거절 횟수 = 피벗 수. 현재가 3 ATR 안의 레벨만 쓴다.
- Wysetrade 기준 점수(0~5점, 많을수록 좋다는 주장): ① 거절 3회 이상 ② 이후 5봉 안에 2 ATR 이상 크게 벗어남 ③ 고점·저점 피벗이 모두 있음(양쪽에서 작동)
  ④ 마지막 거절이 60봉 안(최근) ⑤ 최근 120봉의 극단 고점/저점. '눈에 띔'은 주관적이라 제외.
- Brad Goh 규칙 3: 거절 3회 이상 레벨을 종가로 0.5 ATR 넘게 뚫은 뒤 20봉 안에 되돌아오는 첫 봉(지지→저항).
- Brad Goh 거래: 레벨 + 반전 캔들(장악형) + 이동평균 교차(20봉 단순)의 3중 확인. 손절=레벨 바깥 0.5 ATR(여유), 목표=다음 레벨(거절 2회 이상).
- Trading Channel 거래: 거절 2회 이상 레벨(이중 바닥/천장)에서 같은 색 캔들(저점이면 양봉) + 손절=최근 5봉 스윙 바깥 1 ATR, 목표=1.4R.
- 평가: 접촉 후 10봉 안에 반전 방향 +1 ATR 먼저 vs -1 ATR 먼저. 거래는 R 배수(왕복 0.10% 비용 반영).
- 기준선: 같은 방향의 아무 봉(방향 비율을 맞춰 비교). 접촉: 고가/저가가 레벨 0.25 ATR 안에 들어오고 종가가 레벨을 0.25 ATR 넘게 넘지 않음.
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
from backtest_trendlines import Acc, matched_baseline, p_vs_matched, sim  # noqa: E402

WINDOW = 5
LOOKBACK = 300


def sma(c, n=20):
    out = np.full(len(c), np.nan)
    for i in range(n - 1, len(c)):
        out[i] = c[i - n + 1:i + 1].mean()
    return out


def levels_at(pv, a, h, l, t, price):
    """t 시점에 확정된 피벗으로 만든 레벨 [(가격, 거절 횟수, 크게 벗어남, 양쪽, 최근, 극단)]. 현재가 3 ATR 안만."""
    A = a[t]
    ps = [p for p in pv if p.index + WINDOW <= t and t - p.index <= LOOKBACK]
    ps.sort(key=lambda p: p.price)
    groups, cur = [], []
    for p in ps:
        if cur and p.price - np.mean([q.price for q in cur]) > 0.5 * A:
            groups.append(cur)
            cur = []
        cur.append(p)
    if cur:
        groups.append(cur)
    hi120, lo120 = h[max(0, t - 120):t + 1].max(), l[max(0, t - 120):t + 1].min()
    out = []
    for g in groups:
        lvl = float(np.mean([q.price for q in g]))
        if abs(lvl - price) > 3 * A:
            continue
        away = False
        for p in g:
            seg_h, seg_l = h[p.index:p.index + WINDOW + 1], l[p.index:p.index + WINDOW + 1]
            away = away or ((p.price - seg_l.min() >= 2 * A) if p.kind == "high" else (seg_h.max() - p.price >= 2 * A))
        both = any(q.kind == "high" for q in g) and any(q.kind == "low" for q in g)
        recent = max(q.index for q in g) >= t - 60
        extreme = lvl >= hi120 - 0.5 * A or lvl <= lo120 + 0.5 * A
        out.append((lvl, len(g), bool(away), both, recent, extreme))
    return out


def score(lv) -> int:
    return int(lv[1] >= 3) + int(lv[2]) + int(lv[3]) + int(lv[4]) + int(lv[5])


def touch(h, l, c, t, L, A):
    """레벨 L 접촉과 접근 방향(+1: 아래에서 올라와 저항, -1: 위에서 내려와 지지)."""
    if h[t] >= L - 0.25 * A and c[t] <= L + 0.25 * A and c[t - 1] < L:
        return +1
    if l[t] <= L + 0.25 * A and c[t] >= L - 0.25 * A and c[t - 1] > L:
        return -1
    return 0


EV_KEYS = ("rej3", "rej2", "rej1", "sc0_1", "sc2", "sc3", "sc4p", "flip3", "flip_any", "flip_ma", "base_up", "base_dn")


def run(o, h, l, c):
    a = atr(h, l, c)
    ma = sma(c)
    ma50 = sma(c, 50)
    pv = chart.find_pivots(h, l, WINDOW)
    n = len(c)
    ev: dict[str, list] = {k: [] for k in EV_KEYS}
    acc = {k: Acc() for k in ("v_all3", "v_candle", "v_ma", "v_dbl", "base_long", "base_short")}
    last: dict = {}
    for t in range(80, n - 45):
        A = a[t]
        if not A or math.isnan(A) or math.isnan(ma[t]):
            continue
        ev["base_up"].append(outcome(h, l, c, a, t, c[t], up=True))
        ev["base_dn"].append(outcome(h, l, c, a, t, c[t], up=False))
        acc["base_long"].add(sim(h, l, c, t, +1, c[t] - 1.5 * A, c[t] + 3 * A), c[t], +1)
        acc["base_short"].add(sim(h, l, c, t, -1, c[t] + 1.5 * A, c[t] - 3 * A), c[t], -1)
        lv = levels_at(pv, a, h, l, t, c[t])
        for lev in lv:
            L, cnt = lev[0], lev[1]
            d_in = touch(h, l, c, t, L, A)
            if not d_in:
                continue
            key = round(L / (0.5 * A))
            if t - last.get(("e1", key), -99) >= 10:
                res = outcome(h, l, c, a, t, c[t], up=(-d_in > 0))  # 저항 접근이면 하락 반전 기대
                it = (-d_in, res)
                ev["rej3" if cnt >= 3 else "rej2" if cnt == 2 else "rej1"].append(it)
                sc = score(lev)
                ev["sc0_1" if sc <= 1 else "sc2" if sc == 2 else "sc3" if sc == 3 else "sc4p"].append(it)
                last[("e1", key)] = t
            if cnt >= 2 and t - last.get(("db", key), -99) >= 10:  # Trading Channel 영상: 이중 바닥/천장(=거절 2회 이상 레벨) + 같은 색 캔들
                d = -d_in
                same_color = (c[t] > o[t]) if d > 0 else (c[t] < o[t])
                if same_color:
                    stop = (l[t - 4:t + 1].min() - A) if d > 0 else (h[t - 4:t + 1].max() + A)  # 스윙 바깥 ATR 한 칸
                    risk = abs(c[t] - stop)
                    acc["v_dbl"].add(sim(h, l, c, t, d, stop, c[t] + d * 1.4 * risk), c[t], d)  # 목표 1.4R
                    last[("db", key)] = t
            if cnt >= 2 and t - last.get(("tr", key), -99) >= 10:
                d = -d_in
                bear = c[t] < o[t] and c[t - 1] > o[t - 1] and o[t] >= c[t - 1] and c[t] <= o[t - 1]
                bull = c[t] > o[t] and c[t - 1] < o[t - 1] and o[t] <= c[t - 1] and c[t] >= o[t - 1]
                candle = bear if d < 0 else bull
                cross = any((c[k - 1] >= ma[k - 1] and c[k] < ma[k]) if d < 0 else (c[k - 1] <= ma[k - 1] and c[k] > ma[k]) for k in range(t - 2, t + 1) if not math.isnan(ma[k - 1]))
                others = [x[0] for x in lv if x[1] >= 2 and ((x[0] < c[t] - A) if d < 0 else (x[0] > c[t] + A))]
                if not others or not (candle or cross):
                    continue
                target = max(others) if d < 0 else min(others)
                stop = (max(L, h[t]) + 0.5 * A) if d < 0 else (min(L, l[t]) - 0.5 * A)
                res = sim(h, l, c, t, d, stop, target, hold=40)
                if candle and cross:
                    acc["v_all3"].add(res, c[t], d)
                if candle:
                    acc["v_candle"].add(res, c[t], d)
                if cross:
                    acc["v_ma"].add(res, c[t], d)
                last[("tr", key)] = t
        # 규칙 3(지지→저항): 레벨을 뚫은 뒤 되돌아오는 첫 봉. 거절 3회 이상(flip3), 모든 레벨(flip_any), 50봉 이동평균 이탈 상황(flip_ma)
        for lev in levels_at(pv, a, h, l, t - 1, c[t - 1]):
            L, cnt = lev[0], lev[1]
            key = round(L / (0.5 * A))
            if t - last.get(("fl", key), -99) < 25:
                continue
            broke_dn = c[t - 1] >= L and c[t] < L - 0.5 * A
            broke_up = c[t - 1] <= L and c[t] > L + 0.5 * A
            if not (broke_dn or broke_up):
                continue
            ctx = (not math.isnan(ma50[t])) and ((broke_dn and c[t] < ma50[t]) or (broke_up and c[t] > ma50[t]))
            for k in range(t + 1, min(t + 21, n - 11)):
                hit = None
                if broke_dn and h[k] >= L - 0.25 * A and c[k] <= L + 0.25 * A:
                    hit = (-1, outcome(h, l, c, a, k, c[k], up=False))
                elif broke_up and l[k] <= L + 0.25 * A and c[k] >= L - 0.25 * A:
                    hit = (+1, outcome(h, l, c, a, k, c[k], up=True))
                if hit:
                    ev["flip_any"].append(hit)
                    if cnt >= 3:
                        ev["flip3"].append(hit)
                    if ctx:
                        ev["flip_ma"].append(hit)
                    break
            last[("fl", key)] = t
    return ev, acc


def rate(vals):
    g = Group()
    for v in vals:
        g.add(v)
    return g


def e1_table(label, evs: list[dict]) -> str:
    base_up = rate([x for e in evs for x in e["base_up"]])
    base_dn = rate([x for e in evs for x in e["base_dn"]])
    rows = [f"### {label}: 레벨 접촉 후 반전", "| 구분 | 사건 수 | 반전률(95% 구간) | 방향 맞춘 기준선 | p값 |", "|---|---|---|---|---|"]
    for k, name in (("rej3", "거절 3회 이상"), ("rej2", "거절 2회"), ("rej1", "거절 1회"), ("sc0_1", "Wysetrade 기준 점수 0~1점"), ("sc2", "기준 점수 2점"), ("sc3", "기준 점수 3점"), ("sc4p", "기준 점수 4~5점"), ("flip3", "뚫린 3회 레벨로 되돌아옴(지지→저항)"), ("flip_any", "뚫린 모든 레벨로 되돌아옴(가장 최근 구조 포함)"), ("flip_ma", "뚫린 레벨로 되돌아옴 + 50봉 이동평균 이탈 상황")):
        items = [x for e in evs for x in e[k]]
        g = rate([r for _, r in items])
        if not g.n:
            rows.append(f"| {name} | 0 | - | - | - |")
            continue
        share_up = sum(1 for d, _ in items if d > 0) / len(items)
        base = share_up * base_up.rate + (1 - share_up) * base_dn.rate
        lo, hi = wilson(g)
        se = math.sqrt(base * (1 - base) / g.n)
        z = (g.rate - base) / se if se else 0.0
        p = 2 * (1 - 0.5 * (1 + math.erf(abs(z) / math.sqrt(2))))
        rows.append(f"| {name} | {g.n} | {g.rate * 100:.1f}% ({lo * 100:.0f}~{hi * 100:.0f}) | {base * 100:.1f}% | {p:.2f} |")
    return "\n".join(rows)


def e3_table(label, accs: list[dict]) -> str:
    m = {k: Acc() for k in accs[0]}
    for d in accs:
        for k, v in d.items():
            m[k].r += v.r
            m[k].rr += v.rr
            m[k].dirs += v.dirs
    rows = [f"### {label}: 영상의 거래(레벨 + 반전 캔들 + 이동평균 교차, 손절=레벨 바깥, 목표=다음 레벨)", "| 구분 | 거래 수 | 승률 | 평균 계획 RR | 평균 R(비용 반영, 95% 구간) | 방향 맞춘 기준선 R | p값 |", "|---|---|---|---|---|---|---|"]
    for k, name in (("v_all3", "Brad Goh: 3중 확인(레벨+장악 캔들+이동평균 교차), 목표=다음 레벨"), ("v_candle", "레벨+장악 캔들만"), ("v_ma", "레벨+교차만"), ("v_dbl", "Trading Channel: 레벨(거절 2회+) + 같은 색 캔들, ATR 손절, 1.4R 목표")):
        g = m[k]
        if not g.n:
            rows.append(f"| {name} | 0 | - | - | - | - | - |")
            continue
        lo, hi = g.ci()
        bm = matched_baseline(g, m["base_long"], m["base_short"])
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
        cut = max(0, len(c) - 756 - 80)
        res.append(run(o[cut:], h[cut:], l[cut:], c[cut:]))
    print(e1_table(f"{a.ticker.upper()} 최근 3년", [res[0][0]]))
    print()
    print(e3_table(f"{a.ticker.upper()} 최근 3년", [res[0][1]]))
    if a.pool:
        print()
        print(e1_table(f"합친 표본({len(res)}종목) 최근 3년", [r[0] for r in res]))
        print()
        print(e3_table(f"합친 표본({len(res)}종목) 최근 3년", [r[1] for r in res]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
