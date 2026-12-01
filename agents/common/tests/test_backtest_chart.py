import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import backtest_chart as bt  # noqa: E402


def test_group_wilson_and_z_pvalue():
    a, b = bt.Group(60, 100), bt.Group(40, 100)
    assert math.isclose(a.rate, 0.6) and bt.z_pvalue(a, b) < 0.01
    same = bt.z_pvalue(bt.Group(50, 100), bt.Group(50, 100))
    assert same > 0.99
    lo, hi = bt.wilson(bt.Group(50, 100))
    assert lo < 0.5 < hi and 0.40 < lo and hi < 0.60
    assert math.isnan(bt.z_pvalue(bt.Group(1, 2), bt.Group(1, 2))) and math.isnan(bt.wilson(bt.Group())[0])


def test_outcome_first_touch_wins_and_ties_fail():
    n = 40
    c = np.full(n, 100.0)
    a = np.full(n, 2.0)
    h, l = c.copy(), c.copy()
    h[12] = 103.0  # +1ATR(=102)를 먼저 넘음
    l[15] = 97.0
    assert bt.outcome(h, l, c, a, 10, 100.0, up=True) == 1
    l[12] = 97.0  # 같은 봉에서 위아래 모두 닿으면 실패로 센다
    assert bt.outcome(h, l, c, a, 10, 100.0, up=True) == 0
    assert bt.outcome(h, l, c, a, n - 3, 100.0, up=True) is None  # 보유 기간이 모자라면 제외


def test_expectancy_is_zero_at_fifty_percent_before_costs():
    assert bt.expectancy(0.5, 0.0) == 0 and bt.expectancy(0.5, 0.03) < 0


def test_random_walk_shows_no_fib_edge_and_uses_only_confirmed_pivots():
    rng = np.random.default_rng(7)
    c = 100 * np.exp(np.cumsum(rng.normal(0, 0.015, 1500)))
    h, l, o = c * 1.005, c * 0.995, c
    ev, a = bt.collect(o, h, l, c)
    g = bt.summarize(ev, len(c), len(c))
    assert g["fib"].n > 100 and g["control"].n > 100
    assert abs(g["fib"].rate - g["control"].rate) < 0.12  # 무작위 가격에서는 피보나치와 통제가 비슷하다
    assert bt.z_pvalue(g["fib"], g["control"]) > 0.01


def test_confirmation_events_are_tagged_and_count_not_exceed_touches():
    rng = np.random.default_rng(11)
    c = 100 * np.exp(np.cumsum(rng.normal(0, 0.015, 1500)))
    h, l, o = c * 1.006, c * 0.994, np.r_[c[0], c[:-1]]
    ev, _ = bt.collect(o, h, l, c)
    kinds = {k for _, k, _ in ev}
    assert {"fibc", "ctrlc", "allc"} <= kinds
    g = bt.summarize(ev, len(c), len(c))
    assert 0 < g["fibc"].n <= g["lv0.5"].n + g["lv0.618"].n  # 확인 사건은 접촉 사건보다 많을 수 없다


def test_confluence_events_partition_fib_touches():
    rng = np.random.default_rng(5)
    c = 100 * np.exp(np.cumsum(rng.normal(0, 0.015, 1500)))
    h, l, o = c * 1.006, c * 0.994, np.r_[c[0], c[:-1]]
    ev, _ = bt.collect(o, h, l, c)
    g = bt.summarize(ev, len(c), len(c))
    assert g["fibconf"].n > 0 and g["fibnoconf"].n > 0
    assert g["fibconf"].n + g["fibnoconf"].n <= g["fib"].n  # 50봉이 모자란 초반 사건은 제외되므로 같거나 적다


def test_trend_break_events_and_down_baseline_exist():
    rng = np.random.default_rng(3)
    c = 100 * np.exp(np.cumsum(rng.normal(0, 0.015, 2000)))
    h, l, o = c * 1.006, c * 0.994, np.r_[c[0], c[:-1]]
    ev, _ = bt.collect(o, h, l, c)
    g = bt.summarize(ev, len(c), len(c))
    assert g["brk_dn"].n > 0 and g["brk_up"].n > 0 and g["alld"].n > 1000
    assert 0.3 < g["alld"].rate < 0.7  # 무작위 가격의 하락 기준선은 50% 근처
