import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import backtest_candles as bc  # noqa: E402


def test_signals_detected_on_synthetic_candles_and_random_walk_is_balanced():
    rng = np.random.default_rng(4)
    c = 100 * np.exp(np.cumsum(rng.normal(0, 0.015, 1500)))
    o = np.r_[c[0], c[:-1]]
    h = np.maximum(o, c) * (1 + np.abs(rng.normal(0, 0.012, len(c))))
    l = np.minimum(o, c) * (1 - np.abs(rng.normal(0, 0.012, len(c))))
    ev = bc.run(o, h, l, c)
    assert all(len(ev[k]) > 5 for k, _ in bc.KINDS)
    t = bc.table("T", [ev])
    assert "색 전환" in t and "커지는" in t and "긴 아래꼬리" in t
    ups = [x for x in ev["color_up"] if x is not None]
    assert 0.35 < sum(ups) / len(ups) < 0.65  # 무작위 가격에서는 50% 근처


def test_pattern_run_and_tables():
    rng = np.random.default_rng(12)
    c = 100 * np.exp(np.cumsum(rng.normal(0, 0.02, 2500)))
    o = np.r_[c[0], c[:-1]] * (1 + rng.normal(0, 0.004, len(c)))
    h = np.maximum(o, c) * (1 + np.abs(rng.normal(0, 0.012, len(c))))
    l = np.minimum(o, c) * (1 - np.abs(rng.normal(0, 0.012, len(c))))
    ev, acc = bc.run_patterns(o, h, l, c)
    assert sum(len(ev[k]) for k, _, _ in bc.PAT) > 50 and len(ev["base_up"]) > 1000
    assert "해머" in bc.pat_table("T", [ev]) and "눌림 뒤 첫 신고가" in bc.pullback_table("T", [acc])
