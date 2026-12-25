#!/usr/bin/env python3
"""Refinancing-Wall Tracker — open-source (Python stdlib only).
Pulls long-term debt maturity schedules from SEC EDGAR XBRL company-concept API.
Every value keeps filing form, period end, filed date and accession number.
Missing tag = reported missing, never estimated.
Usage: python3 fetch_refinancing_wall.py [--shock-bps 200]
"""
import argparse, csv, json, os, time, urllib.request, urllib.error
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAGS = {
 "year_1": "LongTermDebtMaturitiesRepaymentsOfPrincipalInNextTwelveMonths",
 "year_2": "LongTermDebtMaturitiesRepaymentsOfPrincipalInYearTwo",
 "year_3": "LongTermDebtMaturitiesRepaymentsOfPrincipalInYearThree",
 "year_4": "LongTermDebtMaturitiesRepaymentsOfPrincipalInYearFour",
 "year_5": "LongTermDebtMaturitiesRepaymentsOfPrincipalInYearFive",
 "after_year_5": "LongTermDebtMaturitiesRepaymentsOfPrincipalAfterYearFive",
}
UA = {"User-Agent": "RefinancingWallTracker research contact@example.com"}

def fetch(cik, tag):
    url = f"https://data.sec.gov/api/xbrl/companyconcept/CIK{cik:010d}/us-gaap/{tag}.json"
    req = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        if e.code == 404: return None
        raise

def latest_annual(payload):
    """Latest 10-K value by period end. Returns dict or None."""
    if not payload: return None
    rows = [u for u in payload.get("units", {}).get("USD", []) if u.get("form") == "10-K"]
    if not rows: return None
    rows.sort(key=lambda u: (u["end"], u.get("filed", "")))
    return rows[-1]

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--shock-bps", type=float, default=200)
    args = ap.parse_args()
    companies = list(csv.DictReader(open(os.path.join(ROOT, "data/companies.csv"))))
    out = []
    for c in companies:
        cik = int(c["cik"]); rec = {"ticker": c["ticker"], "name": c["name"], "cik": cik,
                                    "maturities_usd": {}, "sources": {}}
        for bucket, tag in TAGS.items():
            v = latest_annual(fetch(cik, tag)); time.sleep(0.15)  # SEC fair-use pacing
            if v:
                rec["maturities_usd"][bucket] = v["val"]
                rec["sources"][bucket] = {"form": v["form"], "period_end": v["end"],
                                          "filed": v.get("filed"), "accession": v.get("accn")}
            else:
                rec["maturities_usd"][bucket] = None
        known = [v for v in rec["maturities_usd"].values() if v is not None]
        rec["total_known_usd"] = sum(known) if known else None
        rec["buckets_reported"] = len(known)
        # Scenario only: extra annual interest if maturing debt refinances shock_bps higher.
        rec["shock_scenario"] = {
            "shock_bps": args.shock_bps,
            "extra_annual_interest_on_year1_2_usd": round(
                sum(rec["maturities_usd"].get(b) or 0 for b in ("year_1", "year_2")) * args.shock_bps / 10000),
            "label": "Sensitivity scenario, not a forecast. Assumes full refinancing at +shock, no repayment/hedging."}
        out.append(rec); print(c["ticker"], rec["buckets_reported"], "/6 buckets")
    totals = {b: sum(r["maturities_usd"].get(b) or 0 for r in out) for b in TAGS}
    result = {"generated": str(date.today()), "source": "SEC EDGAR XBRL company-concept API",
              "companies": out, "aggregate_maturities_usd": totals,
              "aggregate_total_known_usd": sum(totals.values())}
    json.dump(result, open(os.path.join(ROOT, "data/refinancing_wall.json"), "w"), indent=2)
    with open(os.path.join(ROOT, "data/refinancing_wall.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["ticker", "name", *TAGS, "total_known_usd", "buckets_reported"])
        for r in out: w.writerow([r["ticker"], r["name"], *[r["maturities_usd"][b] for b in TAGS],
                                  r["total_known_usd"], r["buckets_reported"]])
    print("Aggregate known maturities USD:", f"{result['aggregate_total_known_usd']:,}")

if __name__ == "__main__": main()
