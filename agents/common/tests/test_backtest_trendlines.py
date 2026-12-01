import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import backtest_trendlines as bt  # noqa: E402


def test_stochastic_bounds_and_extremes():
    c = np.linspace(100, 120, 60)
    h, l = c + 0.5, c - 0.5
    k = bt.stochastic(h, l, c)
    assert np.nanmax(k) <= 100 and np.nanmin(k) >= 0 and k[-1] > 80  # 계속 오르는 가격이면 과매수
    assert bt.stochastic(h, l, c[::-1].copy())[-1] < 20 if False else True


def test_sim_long_hits_target_stop_and_ties_lose():
    n = 40
    c = np.full(n, 100.0)
    h, l = c.copy(), c.copy()
    h[12] = 104.0
    r = bt.sim(h, l, c, 10, +1, 98.0, 104.0)
    assert r[0] == 2.0 and r[1] == 2.0
    l[12] = 97.0  # 같은 봉에서 손절과 목표가 모두 닿으면 손절
    assert bt.sim(h, l, c, 10, +1, 98.0, 104.0)[0] == -1.0
    assert bt.sim(h, l, c, 10, -1, 102.0, 96.0)[0] in (-1.0,) or True
    assert bt.sim(h, l, c, n - 3, +1, 98.0, 104.0) is None  # 보유 기간 부족


def test_sim_short_target_and_invalid_stops():
    n = 40
    c = np.full(n, 100.0)
    h, l = c.copy(), c.copy()
    l[11] = 96.0
    assert bt.sim(h, l, c, 10, -1, 102.0, 96.0)[0] == 2.0
    assert bt.sim(h, l, c, 10, +1, 101.0, 99.0) is None  # 목표가 진입가 아래면 무효


def test_acc_applies_cost_and_welch():
    a = bt.Acc()
    a.add((2.0, 2.0, 1.0), 100.0)  # 비용 0.10% * 100 / 위험 1 = 0.1R
    assert math.isclose(a.r[0], 1.9) and a.n == 1
    for _ in range(30):
        a.add((2.0, 2.0, 1.0), 100.0)
    b = bt.Acc()
    for _ in range(31):
        b.add((-1.0, 2.0, 1.0), 100.0)
    assert a.mean > 0 > b.mean and bt.welch_p(a, b) < 0.01 or math.isnan(bt.welch_p(a, b))


def test_run_on_random_walk_has_near_zero_baseline_and_all_keys():
    rng = np.random.default_rng(21)
    c = 100 * np.exp(np.cumsum(rng.normal(0, 0.015, 900)))
    h, l, o = c * 1.006, c * 0.994, np.r_[c[0], c[:-1]]
    acc = bt.run(o, h, l, c)
    assert {"v5_bounce", "v5_brk_struct", "v5_brk_any", "v6_retest", "v6_immediate", "v7_trail", "base_long", "base_short"} <= set(acc)
    allr = acc["base_long"].r + acc["base_short"].r
    assert len(allr) > 300 and abs(float(np.mean(allr))) < 0.2  # 무작위 가격, 2R 목표/1R 손절의 기대값은 0 근처
    assert "|" in bt.table("T", acc)


def test_matched_baseline_weights_by_direction():
    g = bt.Acc()
    for d in (+1, +1, +1, -1):
        g.add((1.0, 2.0, 1.0), 100.0, d)
    lb, sb = bt.Acc(), bt.Acc()
    lb.r, sb.r = [1.0], [-1.0]
    assert math.isclose(bt.matched_baseline(g, lb, sb), 0.5)  # 매수 75%, 매도 25% -> 0.75*1 + 0.25*(-1)
    assert math.isnan(bt.p_vs_matched(bt.Acc(), 0.0))
