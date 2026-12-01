import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from common import report  # noqa: E402

SAMPLE = """🎩 **워런버핏** · AI 재현
### 분석
점검표 숫자를 봤어요 ([Q24]).
둘째 줄이에요.
### 쉬운 요약
하나(추정).
둘(추정).
셋(추정).
### 찬성·반대
✅ 찬성: 숫자가 좋아요 ([Q24]).
❌ 반대: 기술은 평가가 어려워요 ([C16]).
"""


def test_parse_and_render_board():
    d = report.parse_answer(SAMPLE)
    assert d["pros"] == ["숫자가 좋아요 ([Q24])."] and d["cons"] == ["기술은 평가가 어려워요 ([C16])."] and len(d["summary"]) == 3 and len(d["analysis"]) == 2
    md = report.render("TEST", {"buffett": d})
    assert "| 🎩 워런 버핏 | 숫자가 좋아요. | 기술은 평가가 어려워요. |" in md  # 표 안에서는 ID를 뺀다
    assert "**✅ 찬성**" in md and "**❌ 반대**" in md and "투표나 투자 지시가 아니라" in md
    assert "[Q24]" in md  # 아래 인물별 상세에는 ID가 남는다


def test_missing_agents_are_skipped():
    md = report.render("T", {"soros": report.parse_answer(SAMPLE)})
    assert "소로스" in md and "버핏" not in md.split("## 한눈에 보기")[1].split("##")[0]
