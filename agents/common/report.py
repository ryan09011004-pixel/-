"""패널 답변(에이전트별 txt)을 한 장의 보고서로 묶는다: 인물별 요약 + 찬성/반대 한눈표. 모델 호출 없음.

찬성·반대는 투표나 투자 지시가 아니라 '관심 둘 근거'와 '조심할 근거'를 나눠 보여 주는 칸이다.
"""
from __future__ import annotations

import re
from pathlib import Path

NAMES = {"buffett": "🎩 워런 버핏", "graham": "📘 벤저민 그레이엄", "lynch": "🛒 피터 린치", "dalio": "🧭 레이 달리오", "soros": "🌐 조지 소로스", "kimjaewon": "📐 김재원"}
ORDER = ["buffett", "graham", "lynch", "dalio", "soros", "kimjaewon"]


def parse_answer(text: str) -> dict:
    lines = [l.rstrip() for l in text.strip().splitlines() if l.strip()]
    sec, out = None, {"header": lines[0] if lines else "", "analysis": [], "summary": [], "pros": [], "cons": []}
    for l in lines[1:]:
        if l.startswith("###"):
            sec = "analysis" if "분석" in l else "summary" if "요약" in l else "procon" if "찬성" in l else None
            continue
        if sec == "procon":
            if l.startswith("✅ 찬성:"):
                out["pros"].append(l.split(":", 1)[1].strip())
            elif l.startswith("❌ 반대:"):
                out["cons"].append(l.split(":", 1)[1].strip())
        elif sec in ("analysis", "summary"):
            out[sec].append(l)
    return out


def _cell(items: list[str]) -> str:
    return "<br>".join(re.sub(r"\s*\(\[[A-Z]\d{2}\]\)|\s*\[[A-Z]\d{2}\]", "", i).replace("|", "/") for i in items) or "-"


def render(title: str, answers: dict[str, dict], note: str = "") -> str:
    out = [f"# {title}", "", note or "찬성·반대는 투표나 투자 지시가 아니라, 관심 둘 근거와 조심할 근거를 나눠 보여 주는 표입니다.", "", "## 한눈에 보기", "", "| 인물 | ✅ 찬성(관심 둘 근거) | ❌ 반대(조심할 근거) |", "|---|---|---|"]
    for a in ORDER:
        if a in answers:
            out.append(f"| {NAMES[a]} | {_cell(answers[a]['pros'])} | {_cell(answers[a]['cons'])} |")
    for a in ORDER:
        if a not in answers:
            continue
        d = answers[a]
        out += ["", f"## {NAMES[a]}", "", "**쉬운 요약**", ""] + [f"{i}. {l}" for i, l in enumerate(d["summary"], 1)] + ["", "**✅ 찬성**"] + [f"- {x}" for x in d["pros"]] + ["", "**❌ 반대**"] + [f"- {x}" for x in d["cons"]]
    return "\n".join(out) + "\n"


def load_dir(path: Path) -> dict[str, dict]:
    return {a: parse_answer((path / f"{a}.txt").read_text(encoding="utf-8")) for a in ORDER if (path / f"{a}.txt").exists()}
