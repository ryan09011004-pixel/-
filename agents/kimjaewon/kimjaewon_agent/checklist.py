"""피보나치 점검표: 확인된 스윙에 되돌림 좌표를 긋고 현재가의 위치를 비율로만 말한다. 예측·목표가가 아니다.

규칙(결과를 보고 바꾸지 않음): agents/chart.py 와 같은 확인된 피벗(좌우 5봉)만 쓴다. 3년 일봉.
검증 기록(agents/research/chart_video_lessons.md): 최근 3년 미국 대형주 10종목에서 어느 레벨도 같은 방향 아무 곳 기준선보다 낫지 않았다.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import chart  # noqa: E402

MIN_SWING_PCT = 15.0   # 스윙 크기가 이보다 작으면 되돌림 좌표가 잡음에 가깝다
MAX_SWING_AGE = 250    # 스윙 끝이 이보다 오래되면(약 1년) 지금 위치와 관련이 약하다
EVIDENCE = {
    "source": "agents/research/chart_video_lessons.md (최근 3년, NVDA 포함 미국 대형주 10종목 합친 표본)",
    "levels": {"23.6%": 50.0, "38.2%": 48.7, "50.0%": 48.5, "61.8%": 48.5, "78.6%": 49.4},
    "baseline_pct": 52.6,
    "verdict": "어느 레벨도 기준선보다 유의하게 높지 않음(p 0.47~0.99). 검증된 우위 없음.",
}


def _row(cid: str, label: str, value, rule: str, ok: bool | None) -> dict[str, Any]:
    return {"id": cid, "label": label, "value": value, "rule": rule, "result": "확인 불가" if ok is None else "통과" if ok else "미달"}


def analyze_prices(high, low, close, window: int = 5) -> dict[str, Any]:
    high, low, close = (np.asarray(x, float) for x in (high, low, close))
    n = len(close)
    last = float(close[-1])
    pv = chart.find_pivots(high, low, window)
    sw = chart.last_swing(pv)
    rows: list[dict[str, Any]] = []
    out: dict[str, Any] = {"days_of_data": int(n), "pivot_count": len(pv)}
    if not sw:
        rows.append(_row("swing", "확인된 스윙(고점-저점 쌍)이 있는가", None, "있음", None))
        out.update(rows=rows, summary=summarize(rows), swing=None, levels=None, position=None)
        return out
    a, b = sw
    lv = chart.fib_levels(a, b)
    hi, lo = max(a.price, b.price), min(a.price, b.price)
    swing_pct = (hi / lo - 1) * 100
    age = n - 1 - b.index
    direction = "하락 스윙(고점→저점)" if b.price < a.price else "상승 스윙(저점→고점)"
    levels_pct = {k: round(v / last * 100 - 100, 1) for k, v in lv.items()}
    # 현재가가 스윙의 몇 % 되돌림 위치인가(0% = 스윙 끝, 100% = 스윙 시작)
    retr = (last - b.price) / (a.price - b.price) * 100 if a.price != b.price else None
    retr_levels = [0.0, 23.6, 38.2, 50.0, 61.8, 78.6, 100.0]
    zone = None
    if retr is not None:
        for lo_l, hi_l in zip(retr_levels, retr_levels[1:]):
            if lo_l <= retr < hi_l:
                zone = f"{lo_l:.1f}%~{hi_l:.1f}% 구간"
        if retr < 0:
            zone = "스윙 끝을 지나 더 간 상태(되돌림 0% 밖)"
        elif retr >= 100:
            zone = "스윙 시작을 넘은 상태(되돌림 100% 밖)"
    rows += [
        _row("swing_size", "스윙 크기가 잡음보다 큰가(%)", round(swing_pct, 1), f">= {MIN_SWING_PCT}", swing_pct >= MIN_SWING_PCT),
        _row("swing_age", "스윙 끝이 최근인가(봉 수)", int(age), f"<= {MAX_SWING_AGE}", age <= MAX_SWING_AGE),
        _row("inside_range", "현재가가 스윙 범위 안(되돌림 0~100%)에 있는가", None if retr is None else round(retr, 1), "0 ~ 100", None if retr is None else 0 <= retr <= 100),
        _row("pivot_confirmed", "스윙이 확인된 피벗으로만 만들어졌는가(좌우 5봉)", True, "True", True),
    ]
    out.update(
        rows=rows,
        summary=summarize(rows),
        swing={"direction": direction, "size_pct": round(swing_pct, 1), "age_bars": int(age), "start_index": a.index, "end_index": b.index},
        levels_vs_price_pct=levels_pct,
        position={"retracement_pct": None if retr is None else round(retr, 1), "zone": zone},
        evidence=EVIDENCE,
        note="좌표는 예측·목표가가 아니라 참고 좌표입니다. 가격 금액 대신 현재가 대비 비율로만 말합니다. 피보나치 레벨에서 가격이 반응한다는 근거는 이 프로젝트의 과거 검증에서 확인되지 않았습니다.",
    )
    return out


def summarize(rows: list[dict[str, Any]]) -> dict[str, int]:
    s = {"통과": 0, "미달": 0, "확인 불가": 0}
    for r in rows:
        s[r["result"]] += 1
    return s
