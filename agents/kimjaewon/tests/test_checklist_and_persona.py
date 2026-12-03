import numpy as np

from common.format_check import HEADERS
from kimjaewon_agent import checklist as cl
from kimjaewon_agent.quotes import PERSONA_DIR
from kimjaewon_agent.tools import find_similar_cases_impl, known_facts_impl, search_quotes_impl


def _zigzag(n_waves=6, amp=40, base=100.0, per=30):
    """뚜렷한 고점·저점이 번갈아 나오는 합성 가격(고가·저가·종가)."""
    xs = np.linspace(0, n_waves * np.pi, n_waves * per)
    close = base + amp * np.sin(xs) * np.linspace(1.0, 1.2, len(xs))
    return close + 1, close - 1, close


def test_swing_and_levels():
    h, l, c = _zigzag()
    r = cl.analyze_prices(h, l, c)
    assert r["swing"] and r["levels_vs_price_pct"] and r["position"]["zone"]
    assert r["evidence"]["baseline_pct"] == 52.6
    assert "예측·목표가가 아니라" in r["note"]


def test_flat_has_no_swing_or_tiny_swing():
    c = np.full(100, 100.0)
    r = cl.analyze_prices(c, c, c)
    assert r["swing"] is None and r["summary"]["확인 불가"] == 1


def test_no_price_amounts_in_output_keys():
    h, l, c = _zigzag()
    r = cl.analyze_prices(h, l, c)
    assert all(not k.endswith("_price") for k in r)


def test_header_in_prompt_and_no_quotes():
    assert HEADERS["kimjaewon"] in (PERSONA_DIR / "system_prompt.md").read_text(encoding="utf-8")
    assert "가상 인물" in HEADERS["kimjaewon"]
    assert "인용" in search_quotes_impl("피보나치") and "사례" in find_similar_cases_impl("x")
    assert "실존 인물이 아니며" in known_facts_impl()


GOOD = (
    f"{HEADERS['kimjaewon']}\n### 분석\n사용 도구: get_fibonacci_checklist, 스윙은 하락 스윙이고 크기 56.0%, 나이 8봉이에요.\n"
    "현재가는 되돌림 약 61.8% 구간이고 검증된 우위는 없어요(기준선 52.6%, 미국 대형주 3년 기준).\n### 쉬운 요약\n"
    "지금은 61.8% 근처 구간이에요(추정).\n점검 항목이 모두 통과이고 다른 근거가 겹치면 참고할 만해요(추정).\n"
    "새 스윙이 확인돼 좌표가 바뀌면 처음 생각을 다시 따져 볼 신호예요(추정).\n### 찬성·반대\n"
    "✅ 찬성: 스윙이 확인된 피벗으로 만들어졌고 점검이 통과예요.\n❌ 반대: 레벨 반응에 대한 검증된 우위가 없어요."
)


def test_format_passes_without_ids_and_blocks_ids():
    from common.format_check import check_answer

    assert check_answer("kimjaewon", GOOD) == []
    assert any("레지스트리" in p for p in check_answer("kimjaewon", GOOD.replace("(추정).", "(추정) ([K01]).", 1)))
    assert any("가격 숫자" in p for p in check_answer("kimjaewon", GOOD.replace("56.0%", "202달러")))
