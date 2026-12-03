"""패널이 부르는 도구(무료, 모델·SDK 호출 없음): 인용 없음 안내, 사례 없음 안내, 알려진 사실, 피보나치 점검표."""
from __future__ import annotations

from typing import Any

from . import checklist as cl
from .quotes import PERSONA_DIR


def search_quotes_impl(query: str, limit: int = 6) -> str:
    return "김재원은 가상 인물이라 인용할 실제 발언이 없습니다. 인용 없이 '피보나치 규칙 적용'으로만 답하세요."


def find_similar_cases_impl(query: str, limit: int = 3) -> str:
    return "김재원은 가상 인물이라 실제 결정 사례가 없습니다. 사례가 있는 것처럼 말하지 마세요."


def known_facts_impl() -> str:
    return (PERSONA_DIR / "facts.md").read_text(encoding="utf-8")


def checklist_impl(ticker: str) -> dict[str, Any]:
    t = ticker.strip().upper()
    if not t or not all(c.isalnum() or c in ".-^=" for c in t):
        raise ValueError(f"티커 형식이 올바르지 않습니다: {ticker}")
    import yfinance as yf

    df = yf.download(t, period="3y", auto_adjust=True, progress=False)
    if getattr(df.columns, "nlevels", 1) == 2:
        df.columns = df.columns.get_level_values(0)
    df = df.dropna()
    if len(df) < 60:
        raise ValueError("가격 데이터가 부족합니다(티커를 확인하세요).")
    res = cl.analyze_prices(df["High"].to_numpy(), df["Low"].to_numpy(), df["Close"].to_numpy())
    return {"ticker": t, **res}
