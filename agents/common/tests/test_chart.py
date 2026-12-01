import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import chart  # noqa: E402


def zigzag(n=240):
    """고점·저점이 번갈아 나타나는 합성 가격(저점은 오르는 추세, 고점은 거의 수평)."""
    x = np.arange(n)
    base = 100 + 0.15 * x
    wave = 8 * np.sin(x / 6.0)
    close = base + wave
    return close + 1.0, close - 1.0, close


def test_pivots_are_confirmed_and_alternate_roughly():
    h, l, _ = zigzag()
    pv = chart.find_pivots(h, l, 5)
    assert len(pv) >= 10 and all(5 <= p.index < len(h) - 5 for p in pv)  # 마지막 5봉은 미확인이라 제외
    assert {p.kind for p in pv} == {"high", "low"}


def test_fib_math_up_and_down_swings():
    low, high = chart.Pivot(0, 100.0, "low"), chart.Pivot(10, 150.0, "high")
    up = chart.fib_levels(low, high)
    assert up["0.0%"] == 150.0 and up["100.0%"] == 100.0 and up["50.0%"] == 125.0 and up["61.8%"] == 119.1
    assert up["ext 161.8%"] == round(150 + 50 * 0.618, 4)
    down = chart.fib_levels(high, low)  # 하락 스윙: 저점에서 올라오는 방향
    assert down["0.0%"] == 100.0 and down["100.0%"] == 150.0 and down["50.0%"] == 125.0
    assert down["ext 161.8%"] == round(100 - 50 * 0.618, 4)


def test_last_swing_picks_most_recent_opposite_pair():
    pv = [chart.Pivot(1, 5, "low"), chart.Pivot(5, 9, "high"), chart.Pivot(9, 6, "low")]
    a, b = chart.last_swing(pv)
    assert (a.kind, b.kind, a.index, b.index) == ("high", "low", 5, 9)
    assert chart.last_swing([chart.Pivot(1, 5, "low")]) is None


def test_trendline_fits_rising_lows_and_refuses_too_few_touches():
    h, l, _ = zigzag()
    res = chart.analyze(h, l, 5)
    s = res["support"]
    assert s and s["touches"] >= chart.MIN_TOUCHES and s["slope"] > 0 and s["r2"] > 0.9
    two = [chart.Pivot(1, 5, "low"), chart.Pivot(9, 6, "low")]
    assert chart.fit_trendline(two, "low") is None


def test_draw_chart_writes_png(tmp_path):
    h, l, c = zigzag()
    o = c - 0.3
    res = chart.analyze(h, l, 5)
    out = chart.draw_chart([f"2026-01-{(i % 28) + 1:02d}" for i in range(len(c))], o, h, l, c, res, "TEST", tmp_path / "t.png")
    assert out.exists() and out.stat().st_size > 5000
