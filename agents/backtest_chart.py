"""차트 도구(피보나치 구간, 지지 추세선)가 '그냥 아무 곳'보다 반등을 더 잘 만드는지 과거 데이터로 검증한다(무료 Yahoo, 모델 호출 없음).

사용: python backtest_chart.py NVDA                     # 기본: 최근 3년(가장 믿을 만한 기간)
      python backtest_chart.py NVDA --all-windows        # 1·2·3년 비교
      python backtest_chart.py NVDA --pool AAPL MSFT ... # 같은 방식으로 여러 종목을 합친 표본도 같이 본다
설계(미리 고정, 결과를 보고 바꾸지 않음):
- 피벗은 좌우 5봉으로 확정되고, 확정된 뒤의 봉에서만 쓴다(미래 정보 사용 금지).
- 피보나치 사건: 가장 최근 확정 스윙에서 되돌림 38.2·50·61.8% 구간에 처음 닿은 봉(스윙당 구간마다 1번, 확정 후 40봉 안).
  통제 사건: 같은 스윙의 비피보나치 구간 30·44·56·70%.
- 추세선 사건: 최근 확정 저점 3~4개로 맞춘 지지선에 0.25 ATR 이내로 닿고 종가가 선 아래로 0.25 ATR 넘게 깨지지 않은 봉(사건 사이 5봉 이상).
- 결과: 이후 10봉 안에 +1 ATR 먼저(반등) vs -1 ATR 먼저(실패). 기준선은 모든 봉에서 같은 방식으로 잰 값.
- 기대수익(ATR 단위) = 2×반등률 - 1 - 비용(왕복 0.10%를 ATR로 환산). p값은 두 비율 차이의 정규근사 검정.
"""
from __future__ import annotations

import argparse
import math
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chart  # noqa: E402

WINDOW, HOLD, EXPIRE = 5, 10, 40
FIB = (0.382, 0.5, 0.618)
CONTROL = (0.30, 0.44, 0.56, 0.70)
GOLD = (0.5, 0.618)  # 영상 2의 "골드존"
CONFIRM_WITHIN = 3
LEVELS = (0.236, 0.382, 0.5, 0.618, 0.786)  # 레벨별 따로 보기(영상들이 말하는 레벨)
COST = 0.0010


def atr(h, l, c, n=14):
    tr = np.maximum(h[1:] - l[1:], np.maximum(abs(h[1:] - c[:-1]), abs(l[1:] - c[:-1])))
    out = np.full(len(c), np.nan)
    for i in range(n, len(c)):
        out[i] = tr[i - n:i].mean()
    return out


def outcome(h, l, c, a, t, level_ref, up=True):
    """t봉 종가 이후 HOLD봉 안에서 +1ATR 먼저면 1, -1ATR 먼저면 0, 둘 다 없으면 None."""
    if t + HOLD >= len(c) or not a[t] or math.isnan(a[t]):
        return None
    up_t, dn_t = level_ref + a[t], level_ref - a[t]
    if not up:
        up_t, dn_t = dn_t, up_t
    for k in range(t + 1, t + HOLD + 1):
        hit_up = h[k] >= up_t if up else l[k] <= up_t
        hit_dn = l[k] <= dn_t if up else h[k] >= dn_t
        if hit_up and hit_dn:
            return 0  # 같은 봉에서 둘 다 닿으면 보수적으로 실패
        if hit_up:
            return 1
        if hit_dn:
            return 0
    return None


@dataclass
class Group:
    wins: int = 0
    n: int = 0

    def add(self, r):
        if r is not None:
            self.n += 1
            self.wins += r

    @property
    def rate(self):
        return self.wins / self.n if self.n else float("nan")


def collect(o, h, l, c, window=WINDOW):
    """전 구간에서 사건을 모아 (봉 인덱스, 종류, 결과) 목록으로 돌려준다."""
    a = atr(h, l, c)
    pv_all = chart.find_pivots(h, l, window)
    events = []
    # 1) 피보나치/통제: 스윙마다 구간 첫 접촉
    for j in range(1, len(pv_all)):
        p0 = pv_all[j]
        prev = next((q for q in reversed(pv_all[:j]) if q.kind != p0.kind), None)
        if prev is None:
            continue
        conf = p0.index + window  # 확정 시점
        rng = abs(p0.price - prev.price)
        up_swing = p0.price > prev.price  # 저점→고점이면 이후 되돌림은 아래로
        nxt = next((q.index for q in pv_all[j + 1:] if q.kind != p0.kind), len(c))
        for ratios, kind in ((FIB, "fib"), (CONTROL, "control"), (LEVELS, "lv")):
            for r in ratios:
                lvl = p0.price - rng * r if up_swing else p0.price + rng * r
                for t in range(conf + 1, min(conf + EXPIRE, len(c) - 1, nxt + window)):
                    touched = l[t] <= lvl if up_swing else h[t] >= lvl
                    if touched:
                        if kind in ("fib", "control") and (kind == "control" or r in GOLD):
                            for k in range(t, min(t + CONFIRM_WITHIN + 1, len(c) - 1)):  # 접촉 후 3봉 안에 반전 캔들
                                ok = (c[k] > o[k] and c[k] > h[k - 1]) if up_swing else (c[k] < o[k] and c[k] < l[k - 1])
                                if ok:
                                    events.append((k, "fibc" if kind == "fib" else "ctrlc", outcome(h, l, c, a, k, c[k], up=up_swing)))
                                    break
                        if kind == "fib" and t >= 50 and a[t] and not math.isnan(a[t]):  # 이동평균(50봉)과 겹치는지(영상 2·3의 '겹침')
                            near_ma = abs(lvl - c[t - 49:t + 1].mean()) <= 0.5 * a[t]
                            events.append((t, "fibconf" if near_ma else "fibnoconf", outcome(h, l, c, a, t, c[t], up=up_swing)))
                        events.append((t, f"lv{r}" if kind == "lv" else kind, outcome(h, l, c, a, t, c[t], up=up_swing)))  # 반등 = 스윙 방향 재개(상승 스윙 뒤 되돌림이면 위로, 하락 스윙이면 아래로)
                        break
    # 2) 지지 추세선: 확정 저점 3~4개 (미래 정보 없이 t 시점에 확정된 것만)
    last_event = -99
    for t in range(60, len(c) - HOLD - 1):
        lows = [p for p in pv_all if p.kind == "low" and p.index + window <= t][-4:]
        if len(lows) < 3 or not a[t] or math.isnan(a[t]):
            continue
        x = np.array([p.index for p in lows], float)
        y = np.array([p.price for p in lows], float)
        s, b = np.polyfit(x, y, 1)
        line = s * t + b
        if l[t] <= line + 0.25 * a[t] and c[t] >= line - 0.25 * a[t] and t - last_event >= 5:
            events.append((t, "trend", outcome(h, l, c, a, t, c[t], up=True)))
            last_event = t
    # 3) 추세선 돌파(영상 4): 확정 고점·저점 3~4개로 만든 선을 처음 0.25 ATR 넘게 종가가 벗어난 봉
    last_dn = last_up = -99
    for t in range(61, len(c) - HOLD - 1):
        if not a[t] or math.isnan(a[t]):
            continue
        lows = [p for p in pv_all if p.kind == "low" and p.index + window <= t][-4:]
        highs = [p for p in pv_all if p.kind == "high" and p.index + window <= t][-4:]
        if len(lows) >= 3:
            sl, ic = np.polyfit([p.index for p in lows], [p.price for p in lows], 1)
            if sl > 0 and c[t] < sl * t + ic - 0.25 * a[t] and c[t - 1] >= sl * (t - 1) + ic - 0.25 * a[t] and t - last_dn >= 5:  # 상승 추세선 이탈 -> 하락 기대
                events.append((t, "brk_dn", outcome(h, l, c, a, t, c[t], up=False)))
                last_dn = t
        if len(highs) >= 3:
            sl, ic = np.polyfit([p.index for p in highs], [p.price for p in highs], 1)
            if sl < 0 and c[t] > sl * t + ic + 0.25 * a[t] and c[t - 1] <= sl * (t - 1) + ic + 0.25 * a[t] and t - last_up >= 5:  # 하락 추세선 돌파 -> 상승 기대
                events.append((t, "brk_up", outcome(h, l, c, a, t, c[t], up=True)))
                last_up = t
    events += [(t, "alld", outcome(h, l, c, a, t, c[t], up=False)) for t in range(30, len(c) - HOLD - 1)]
    events += [(t, "all", outcome(h, l, c, a, t, c[t], up=True)) for t in range(30, len(c) - HOLD - 1)]
    events += [(k, "allc", outcome(h, l, c, a, k, c[k], up=True)) for k in range(30, len(c) - HOLD - 1) if c[k] > o[k] and c[k] > h[k - 1]]  # 같은 반전 캔들을 아무 데서나
    return events, a


def z_pvalue(g1: Group, g2: Group) -> float:
    if g1.n < 5 or g2.n < 5:
        return float("nan")
    p = (g1.wins + g2.wins) / (g1.n + g2.n)
    se = math.sqrt(p * (1 - p) * (1 / g1.n + 1 / g2.n))
    if se == 0:
        return 1.0
    z = (g1.rate - g2.rate) / se
    return 2 * (1 - 0.5 * (1 + math.erf(abs(z) / math.sqrt(2))))


def wilson(g: Group, z=1.96):
    if not g.n:
        return (float("nan"), float("nan"))
    p, n = g.rate, g.n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    m = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - m) / d, (c + m) / d)


def summarize(events, n_bars: int, window_bars: int) -> dict[str, Group]:
    lo = n_bars - window_bars
    groups = {k: Group() for k in ("fib", "control", "trend", "all")}
    for t, kind, r in events:
        if t >= lo:
            groups.setdefault(kind, Group()).add(r)
    return groups


def expectancy(rate: float, cost_atr: float) -> float:
    return 2 * rate - 1 - cost_atr


def run_ticker(ticker: str, windows=(252, 504, 756)) -> dict:
    df = chart.load(ticker, 61)  # 약 5년
    o, h, l, c = (df[k].to_numpy(float) for k in ("Open", "High", "Low", "Close"))
    ev, a = collect(o, h, l, c)
    cost_atr = float(np.nanmean(COST * c[30:] / a[30:]))
    return {"ticker": ticker, "bars": len(c), "events": ev, "cost_atr": cost_atr, "windows": {w: summarize(ev, len(c), w) for w in windows}}


def pooled(results: list[dict], w: int) -> dict[str, Group]:
    out: dict[str, Group] = {}
    for r in results:
        for k, g in r["windows"][w].items():
            o = out.setdefault(k, Group())
            o.n += g.n
            o.wins += g.wins
    return out


def fmt(groups: dict[str, Group], cost_atr: float) -> list[str]:
    rows = []
    for k, name in (("fib", "피보나치 구간(38.2·50·61.8)"), ("control", "통제 구간(30·44·56·70)"), ("trend", "지지 추세선 접촉"), ("all", "아무 봉(기준선)")):
        g = groups[k]
        lo, hi = wilson(g)
        rows.append(f"| {name} | {g.n} | {g.rate * 100:.1f}% ({lo * 100:.0f}~{hi * 100:.0f}) | {expectancy(g.rate, cost_atr):+.2f} |" if g.n else f"| {name} | 0 | - | - |")
    p1, p2 = z_pvalue(groups["fib"], groups["control"]), z_pvalue(groups["trend"], groups["all"])
    rows.append(f"| 피보나치 vs 통제 p값 / 추세선 vs 기준선 p값 | | {p1:.2f} / {p2:.2f} | |")
    return rows


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("ticker")
    ap.add_argument("--pool", nargs="*", default=[])
    ap.add_argument("--trendbreak", action="store_true", help="추세선 돌파 진입 규칙 검증(영상 4)")
    ap.add_argument("--confluence", action="store_true", help="피보나치 구간이 50봉 이동평균과 겹칠 때 vs 아닐 때")
    ap.add_argument("--confirm", action="store_true", help="골드존(50·61.8%)+반전 캔들 확인 규칙 검증")
    ap.add_argument("--levels", action="store_true", help="23.6·38.2·50·61.8·78.6% 레벨별 반등률도 출력")
    ap.add_argument("--all-windows", action="store_true", help="1·2·3년을 모두 출력(기본은 검증에서 가장 믿을 만했던 3년만)")
    a = ap.parse_args()
    res = [run_ticker(a.ticker.upper())] + [run_ticker(t.upper()) for t in a.pool]
    wins = ((252, "최근 1년"), (504, "최근 2년"), (756, "최근 3년")) if a.all_windows else ((756, "최근 3년"),)
    for w, label in wins:
        print(f"\n### {a.ticker.upper()} {label}\n| 구분 | 사건 수 | 반등률(95% 구간) | 기대수익(ATR, 비용 반영) |\n|---|---|---|---|")
        print("\n".join(fmt(res[0]["windows"][w], res[0]["cost_atr"])))
        if a.pool:
            print(f"\n#### 합친 표본({len(res)}종목) {label}\n| 구분 | 사건 수 | 반등률(95% 구간) | 기대수익(ATR, 비용 반영) |\n|---|---|---|---|")
            print("\n".join(fmt(pooled(res, w), float(np.mean([r['cost_atr'] for r in res])))))
    if a.trendbreak:
        for label, groups in [("NVDA", res[0]["windows"][756])] + ([(f"합친 표본({len(res)}종목)", pooled(res, 756))] if a.pool else []):
            print(f"\n### {label} 3년, 추세선 돌파 진입\n| 구분 | 사건 수 | 기대 방향 반등률(95% 구간) | 기준선 |\n|---|---|---|---|")
            for k, name, base in (("brk_dn", "상승 추세선 이탈 후 하락 기대", "alld"), ("brk_up", "하락 추세선 돌파 후 상승 기대", "all"), ("trend", "지지선 접촉 후 반등(바운스)", "all")):
                g, b = groups.get(k, Group()), groups.get(base, Group())
                lo, hi = wilson(g)
                print(f"| {name} | {g.n} | {g.rate * 100:.1f}% ({lo * 100:.0f}~{hi * 100:.0f}) | {b.rate * 100:.1f}% (p {z_pvalue(g, b):.2f}) |" if g.n else f"| {name} | 0 | - | - |")
    if a.confluence:
        for label, groups in [("NVDA", res[0]["windows"][756])] + ([(f"합친 표본({len(res)}종목)", pooled(res, 756))] if a.pool else []):
            print(f"\n### {label} 3년, 피보나치 + 이동평균(50봉) 겹침\n| 구분 | 사건 수 | 반등률(95% 구간) |\n|---|---|---|")
            for k, name in (("fibconf", "피보나치 구간이 50봉 이동평균과 겹침(0.5 ATR 이내)"), ("fibnoconf", "겹치지 않음"), ("all", "아무 봉(기준선)")):
                g = groups.get(k, Group())
                lo, hi = wilson(g)
                print(f"| {name} | {g.n} | {g.rate * 100:.1f}% ({lo * 100:.0f}~{hi * 100:.0f}) |" if g.n else f"| {name} | 0 | - |")
            print(f"겹침 vs 안 겹침 p값 {z_pvalue(groups['fibconf'], groups['fibnoconf']):.2f}, 겹침 vs 기준선 p값 {z_pvalue(groups['fibconf'], groups['all']):.2f}")
    if a.confirm:
        for label, groups in [("NVDA", res[0]["windows"][756])] + ([(f"합친 표본({len(res)}종목)", pooled(res, 756))] if a.pool else []):
            print(f"\n### {label} 3년, 골드존 + 반전 캔들 확인\n| 구분 | 사건 수 | 반등률(95% 구간) |\n|---|---|---|")
            for k, name in (("fibc", "골드존(50·61.8%) 접촉 후 반전 캔들"), ("ctrlc", "통제 구간 접촉 후 같은 반전 캔들"), ("allc", "같은 반전 캔들을 아무 데서나"), ("lv0.5", "50% 접촉만(확인 없음)"), ("lv0.618", "61.8% 접촉만(확인 없음)")):
                g = groups.get(k, Group())
                lo, hi = wilson(g)
                print(f"| {name} | {g.n} | {g.rate * 100:.1f}% ({lo * 100:.0f}~{hi * 100:.0f}) |" if g.n else f"| {name} | 0 | - |")
            print(f"골드존+확인 vs 통제+확인 p값 {z_pvalue(groups['fibc'], groups['ctrlc']):.2f}, 골드존+확인 vs 아무 데서나 p값 {z_pvalue(groups['fibc'], groups['allc']):.2f}")
    if a.levels:
        for label, groups, cost in [("NVDA", res[0]["windows"][756], res[0]["cost_atr"])] + ([(f"합친 표본({len(res)}종목)", pooled(res, 756), float(np.mean([r["cost_atr"] for r in res])))] if a.pool else []):
            print(f"\n### {label} 3년, 레벨별\n| 레벨 | 사건 수 | 반등률(95% 구간) | 아무 봉 대비 p값 |\n|---|---|---|---|")
            for r_ in LEVELS:
                g = groups.get(f"lv{r_}", Group())
                lo, hi = wilson(g)
                print(f"| {r_ * 100:.1f}% | {g.n} | {g.rate * 100:.1f}% ({lo * 100:.0f}~{hi * 100:.0f}) | {z_pvalue(g, groups['all']):.2f} |")
    return 0


if __name__ == "__main__":
    sys.exit(main())
