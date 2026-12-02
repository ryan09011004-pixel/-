import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import backtest_chart as bc  # noqa: E402
import backtest_levels as bl  # noqa: E402
import chart  # noqa: E402


def ranging(n=700, seed=2):
    rng = np.random.default_rng(seed)
    x = np.arange(n)
    c = 100 + 6 * np.sin(x / 7.0) + rng.normal(0, 0.4, n)
    return c, c + 0.8, c - 0.8


def test_levels_have_attributes_and_stay_near_price():
    c, h, l = ranging()
    a = bc.atr(h, l, c)
    pv = chart.find_pivots(h, l, 5)
    lv = bl.levels_at(pv, a, h, l, 600, c[600])
    assert lv and max(x[1] for x in lv) >= 3  # 횡보장은 같은 가격대를 여러 번 거절한다
    assert all(len(x) == 6 and abs(x[0] - c[600]) <= 3 * a[600] for x in lv)
    assert 0 <= max(bl.score(x) for x in lv) <= 5


def test_touch_direction():
    c = np.array([99.0, 99.9, 100.0])
    h = np.array([99.5, 100.1, 100.2])
    l = np.array([98.5, 99.4, 99.6])
    assert bl.touch(h, l, c, 2, 100.2, 1.0) == 1  # 아래에서 올라와 저항에 접촉


def test_run_returns_event_groups_and_tables():
    c, h, l = ranging(900)
    o = np.r_[c[0], c[:-1]]
    ev, acc = bl.run(o, h, l, c)
    assert len(ev["rej3"]) > 5 and len(ev["base_up"]) > 500
    assert sum(len(ev[k]) for k in ("sc0_1", "sc2", "sc3", "sc4p")) == sum(len(ev[k]) for k in ("rej3", "rej2", "rej1"))  # 같은 사건을 두 방식으로 나눔
    assert "기준 점수" in bl.e1_table("T", [ev]) and "3중 확인" in bl.e3_table("T", [acc]) and "1.4R" in bl.e3_table("T", [acc])
    assert acc["v_dbl"].n > 3  # 횡보장에서는 이중 바닥/천장 거래가 나온다
