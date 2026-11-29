#!/usr/bin/env python3
"""교통 패스 손익 계산기.

사용법: python3 pass_breakeven.py trips.json [--top 5] [--max-passes 3]

trips.json 형식은 SKILL.md 참고. 표준 라이브러리만 사용한다.
"""
import argparse
import itertools
import json
import sys


def covers(pass_, trip):
    ops = pass_.get("covers", ["*"])
    return "*" in ops or trip.get("operator") in ops


def placements(pass_, all_days):
    """패스를 쓸 수 있는 날짜 집합 후보들을 돌려준다."""
    n = int(pass_["days"])
    lo, hi = min(all_days), max(all_days)
    if pass_.get("consecutive", True):
        return [frozenset(range(s, s + n)) for s in range(lo, hi + 1)]
    window = int(pass_.get("valid_window", hi - lo + 1))
    days = sorted(all_days)
    out = set()
    for combo in itertools.combinations(days, min(n, len(days))):
        if combo[-1] - combo[0] < window:
            out.add(frozenset(combo))
    return list(out)


def cost(plan, trips):
    """plan: [(pass, day_set)] → (총비용, 날짜별 커버 정보)."""
    total = sum(p["price"] for p, _ in plan)
    detail = []
    for t in trips:
        by = next((p["name"] for p, ds in plan if t["day"] in ds and covers(p, t)), None)
        if by is None:
            total += t["fare"]
        detail.append((t, by))
    return total, detail


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--top", type=int, default=5)
    ap.add_argument("--max-passes", type=int, default=3)
    args = ap.parse_args()

    with open(args.file, encoding="utf-8") as f:
        data = json.load(f)
    cur = data.get("currency", "")
    trips = data["trips"]
    passes = data.get("passes", [])
    for t in trips:
        if t.get("fare") is None:
            sys.exit(f"요금이 없는 구간: {t}. 추정치라도 넣고 estimated: true 로 표시하세요.")
    all_days = {t["day"] for t in trips}
    baseline = sum(t["fare"] for t in trips)

    results = {}
    for k in range(0, min(args.max_passes, len(passes)) + 1):
        for subset in itertools.combinations(passes, k):
            for places in itertools.product(*(placements(p, all_days) for p in subset)):
                plan = list(zip(subset, places))
                total, detail = cost(plan, trips)
                # 실제로 아무것도 커버하지 못하는 패스가 낀 조합은 제외
                used = {by for _, by in detail if by}
                if any(p["name"] not in used for p in subset):
                    continue
                key = tuple(sorted((p["name"], tuple(sorted(ds))) for p, ds in plan))
                if key not in results or results[key][0] > total:
                    results[key] = (total, plan, detail)

    ranked = sorted(results.values(), key=lambda r: r[0])
    est = any(t.get("estimated") for t in trips)

    print(f"개별 요금 합계(패스 없음): {baseline:,} {cur}" + ("  (추정 요금 포함)" if est else ""))
    print()
    print("| 순위 | 조합 | 총비용 | 개별 요금 대비 |")
    print("|---|---|---|---|")
    for i, (total, plan, _) in enumerate(ranked[: args.top], 1):
        name = " + ".join(
            f"{p['name']} (Day {'/'.join(map(str, sorted(ds & all_days) or sorted(ds)))})" for p, ds in plan
        ) or "패스 없이 개별 요금/교통카드"
        diff = total - baseline
        print(f"| {i} | {name} | {total:,} {cur} | {diff:+,} {cur} |")

    best_total, best_plan, best_detail = ranked[0]
    print()
    print("### 1순위 날짜별 내역")
    for t, by in sorted(best_detail, key=lambda x: x[0]["day"]):
        how = f"패스: {by}" if by else f"{t['fare']:,} {cur}"
        print(f"- Day {t['day']}: {t.get('from', '?')} → {t.get('to', '?')} ({t.get('operator', '-')}) — {how}")

    print()
    print("### 패스별 손익분기")
    for p in passes:
        best_cov = 0
        best_ds = None
        for ds in placements(p, all_days):
            cov = sum(t["fare"] for t in trips if t["day"] in ds and covers(p, t))
            if cov > best_cov:
                best_cov, best_ds = cov, ds
        verdict = "이득" if best_cov > p["price"] else "손해"
        where = f"Day {'/'.join(map(str, sorted(best_ds & all_days)))}" if best_ds else "-"
        print(f"- {p['name']}: 가격 {p['price']:,} vs 최대 커버 요금 {best_cov:,} ({where}) → {verdict} "
              f"({best_cov - p['price']:+,} {cur})")

    with_pass = [r[0] for r in ranked if r[1]]
    if baseline and with_pass and abs(min(with_pass) - baseline) / baseline <= 0.05:
        print()
        print("※ 차이가 5% 이내 — 비용은 비슷하니 편의성(표 구매 시간, 좌석 지정)으로 결정하세요.")


if __name__ == "__main__":
    main()
