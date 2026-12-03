"""국내 종목 PER·PBR 직접 계산 (KRX 키 없이, 무료): Yahoo 종가 x DART 유통주식수, DART 지배주주 순이익·자본.

사용: python agents/kr_valuation.py 272210 [--json]
환경변수 DART_API_KEY 필요. 추정치다: 주식 수는 마지막 사업보고서(연 1회) 기준이라 그 뒤 증자·자사주 변동은 반영되지 않는다.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import date
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
DART = "https://opendart.fss.or.kr/api/"
OWNERS_NI = "ifrs-full_ProfitLossAttributableToOwnersOfParent"
OWNERS_EQ = "ifrs-full_EquityAttributableToOwnersOfParent"


def dart(path: str, key: str, **p):
    r = requests.get(DART + path, params={"crtfc_key": key, **p}, timeout=40)
    r.raise_for_status()
    return r.json()


def corp_code(sym: str) -> tuple[str, str]:
    cache = ROOT / "trader-kr/cache/dart/corpcode.json"
    c = json.loads(cache.read_text(encoding="utf-8"))["codes"][sym]
    return c["corp_code"], c["name"]


def latest_report(cc: str, key: str, today: date):
    """가장 최근에 나온 보고서(3분기 > 반기 > 1분기 > 사업보고서) 연결 재무제표."""
    for y in (today.year, today.year - 1):
        for rc in ("11014", "11012", "11013", "11011"):
            d = dart("fnlttSinglAcntAll.json", key, corp_code=cc, bsns_year=y, reprt_code=rc, fs_div="CFS")
            if d.get("status") == "000" and d.get("list"):
                return y, rc, d["list"]
    raise SystemExit("DART 재무제표를 찾지 못했습니다")


def amount(rows, acc_id, field):
    for r in rows:
        if r["account_id"] == acc_id and r.get(field) not in (None, "", "-"):
            return int(r[field].replace(",", ""))
    return None


def price(sym: str) -> float:
    r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}.KS?range=5d", timeout=40, headers={"User-Agent": "Mozilla/5.0"})
    res = r.json()["chart"]["result"]
    if not res:
        r = requests.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}.KQ?range=5d", timeout=40, headers={"User-Agent": "Mozilla/5.0"})
        res = r.json()["chart"]["result"]
    closes = [c for c in res[0]["indicators"]["quote"][0]["close"] if c]
    return float(closes[-1])


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("symbol")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    key = os.environ.get("DART_API_KEY") or os.environ.get("API_K_DART")
    if not key:
        raise SystemExit("DART_API_KEY 환경변수가 없습니다")
    today = date.today()
    cc, name = corp_code(a.symbol)
    y, rc, rows = latest_report(cc, key, today)
    ni_ytd = amount(rows, OWNERS_NI, "thstrm_add_amount") if rc != "11011" else amount(rows, OWNERS_NI, "thstrm_amount")
    ni_prev_ytd = amount(rows, OWNERS_NI, "frmtrm_add_amount") if rc != "11011" else None
    eq = amount(rows, OWNERS_EQ, "thstrm_amount")
    # 직전 사업연도 지배주주 순이익, 주식 수
    fy_year = y - 1 if rc != "11011" else y
    fy = dart("fnlttSinglAcntAll.json", key, corp_code=cc, bsns_year=fy_year, reprt_code="11011", fs_div="CFS")["list"]
    ni_fy = amount(fy, OWNERS_NI, "thstrm_amount")
    ttm = ni_fy if rc == "11011" else ni_fy - ni_prev_ytd + ni_ytd
    st = dart("stockTotqySttus.json", key, corp_code=cc, bsns_year=fy_year, reprt_code="11011")["list"]
    common = next(r for r in st if r["se"] == "보통주")
    shares = int(common["distb_stock_co"].replace(",", ""))
    px = price(a.symbol)
    cap = px * shares
    out = {
        "종목": f"{name} ({a.symbol})", "기준 보고서": f"{y} {rc}", "종가": px, "유통주식수": shares, "주식수 기준일": common["stlm_dt"],
        "시가총액(원)": cap, "최근4분기 지배주주 순이익(원)": ttm, "직전 사업연도 순이익(원)": ni_fy, "지배주주 자본(원)": eq,
        "EPS(원)": ttm / shares, "PER(최근4분기)": cap / ttm if ttm > 0 else None, "PER(직전 사업연도)": cap / ni_fy if ni_fy > 0 else None,
        "PBR": cap / eq if eq and eq > 0 else None, "ROE(최근4분기,%)": ttm / eq * 100 if eq and eq > 0 else None,
    }
    if a.json:
        print(json.dumps(out, ensure_ascii=False, indent=1))
    else:
        for k, v in out.items():
            print(f"{k}: {v:,.2f}" if isinstance(v, float) else f"{k}: {v:,}" if isinstance(v, int) and not isinstance(v, bool) else f"{k}: {v}")
        print("추정치입니다: 주식 수는 마지막 사업보고서 기준이고 종가는 Yahoo입니다. 투자 권유가 아닙니다.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
