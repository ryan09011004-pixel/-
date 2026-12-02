import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import backtest_structure as bs  # noqa: E402


def test_bos_events_exist_and_partition_into_trend_and_reversal():
    rng = np.random.default_rng(8)
    c = 100 * np.exp(np.cumsum(rng.normal(0.0004, 0.014, 1400)))
    h, l, o = c * 1.006, c * 0.994, np.r_[c[0], c[:-1]]
    acc = bs.run(o, h, l, c)
    g = acc["bos_all"]
    assert g.n > 20 and acc["bos_trend"].n + acc["bos_reversal"].n <= g.n  # 구조가 불분명한 돌파는 분류에서 빠진다
    assert acc["base_long"].n > 500 and abs(float(np.mean(acc["base_long"].r + acc["base_short"].r))) < 0.25
    assert "구조 돌파 전체" in bs.table("T", acc)
