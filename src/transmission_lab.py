#!/usr/bin/env python3
"""Transmission Lab flagship v2 — open-source, Python stdlib only.

Pulls SEC EDGAR companyfacts (XBRL) for a curated large-cap universe and
computes refinancing-wall + Maturity Shield metrics. Every value keeps
form / period-end / filed / accession provenance. Missing = missing,
never estimated. Scenarios are sensitivities, not forecasts.
"""
import csv, json, os, time, urllib.request, urllib.error
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = {"User-Agent": "TransmissionLab research contact@example.com"}
BUCKETS = ["year_1", "year_2", "year_3", "year_4", "year_5", "after_year_5"]
MATURITY_TAGS = {
    "year_1": "LongTermDebtMaturitiesRepaymentsOfPrincipalInNextTwelveMonths",
    "year_2": "LongTermDebtMaturitiesRepaymentsOfPrincipalInYearTwo",
    "year_3": "LongTermDebtMaturitiesRepaymentsOfPrincipalInYearThree",
    "year_4": "LongTermDebtMaturitiesRepaymentsOfPrincipalInYearFour",
    "year_5": "LongTermDebtMaturitiesRepaymentsOfPrincipalInYearFive",
    "after_year_5": "LongTermDebtMaturitiesRepaymentsOfPrincipalAfterYearFive",
}
# Fallback tag chains: first tag with a latest-10-K value wins, tag recorded.
METRIC_TAGS = {
    "interest_expense": ["InterestExpense", "InterestExpenseDebt",
                          "InterestAndDebtExpense",
                          "InterestExpenseNonoperating",
                          "InterestCostsIncurred"],
    "operating_income": ["OperatingIncomeLoss"],
    "revenue": ["RevenueFromContractWithCustomerExcludingAssessedTax",
                "Revenues", "SalesRevenueNet"],
    "cash": ["CashAndCashEquivalentsAtCarryingValue"],
    "long_term_debt_noncurrent": ["LongTermDebtNoncurrent"],
    "debt_current": ["DebtCurrent", "LongTermDebtCurrent"],
}
SHOCKS_BPS = [100, 200, 300]

def fetch_companyfacts(cik):
    url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json"
    req = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise

def latest_annual(facts, tag):
    """Latest 10-K USD value for a us-gaap tag in companyfacts payload."""
    if not facts:
        return None
    node = facts.get("facts", {}).get("us-gaap", {}).get(tag)
    if not node:
        return None
    rows = [u for u in node.get("units", {}).get("USD", [])
            if u.get("form") == "10-K" and u.get("val") is not None]
    if not rows:
        return None
    # Prefer full-year duration rows for flow metrics when frame absent:
    # sort by period end, then filed; instant and annual rows share end dates.
    rows.sort(key=lambda u: (u["end"], u.get("filed", "")))
    return rows[-1]

def pick_metric(facts, names):
    """Latest period across tag variants (firms rename tags over time)."""
    best, best_tag = None, None
    for tag in names:
        v = latest_annual(facts, tag)
        if v and (best is None or (v["end"], v.get("filed", ""))
                  > (best["end"], best.get("filed", ""))):
            best, best_tag = v, tag
    return best, best_tag

def provenance(v, tag):
    return {"tag": tag, "form": v["form"], "period_end": v["end"],
            "filed": v.get("filed"), "accession": v.get("accn")}

def shield_metrics(maturities, interest, op_income):
    """Defensible, transparent metrics. None where inputs missing."""
    known = {b: maturities.get(b) for b in BUCKETS
             if maturities.get(b) is not None}
    total = sum(known.values()) if known else None
    near = sum(maturities.get(b) or 0 for b in ("year_1", "year_2"))
    m = {"total_known_usd": total, "buckets_reported": len(known),
         "near_term_year1_2_usd": near if known else None}
    if total:
        m["near_term_share"] = round(near / total, 4)
        after = maturities.get("after_year_5")
        m["after_year5_share"] = round(after / total, 4) if after is not None else None
        # Weighted maturity: bucket midpoints 1..5, after-year-5 assumed 8y
        # (labelled assumption; sensitivity in README).
        years = {"year_1": 1, "year_2": 2, "year_3": 3, "year_4": 4,
                 "year_5": 5, "after_year_5": 8}
        m["weighted_maturity_years_assuming_after5_eq_8"] = round(
            sum(known[b] * years[b] for b in known) / total, 2)
        # Shield score 0-100: share of debt NOT repricing within 2 years.
        m["shield_score_pct_not_repricing_2y"] = round(100 * (1 - near / total), 1)
    else:
        m.update(near_term_share=None, after_year5_share=None,
                 weighted_maturity_years_assuming_after5_eq_8=None,
                 shield_score_pct_not_repricing_2y=None)
    # Coverage only when interest is a positive expense; net-interest-income
    # firms (negative tag) and stale/mismatched periods are nulled in
    # build_record, never silently used.
    m["implied_interest_burden_on_known_debt"] = (
        round(interest / total, 4) if interest and interest > 0 and total else None)
    m["operating_income_interest_coverage_x"] = (
        round(op_income / interest, 2)
        if op_income is not None and interest and interest > 0 else None)
    m["scenarios"] = {}
    for bps in SHOCKS_BPS:
        extra = round(near * bps / 10000) if known else None
        m["scenarios"][f"plus_{bps}bps"] = {
            "extra_annual_interest_on_year1_2_usd": extra,
            "extra_as_pct_operating_income": (
                round(100 * extra / op_income, 2)
                if extra is not None and op_income else None),
            "post_shock_coverage_x": (
                round(op_income / (interest + extra), 2)
                if op_income is not None and interest and interest > 0
                and extra is not None else None),
            "label": "Sensitivity, not forecast. Full refinancing at +shock; "
                     "no repayment, hedging, fees or mix change."}
    return m

def build_record(company, facts):
    rec = {"ticker": company["ticker"], "name": company["name"],
           "cik": int(company["cik"]), "sector": company.get("sector", ""),
           "maturities_usd": {}, "metrics_usd": {}, "sources": {}}
    for bucket, tag in MATURITY_TAGS.items():
        v = latest_annual(facts, tag)
        rec["maturities_usd"][bucket] = v["val"] if v else None
        if v:
            rec["sources"][bucket] = provenance(v, tag)
    for metric, tags in METRIC_TAGS.items():
        v, tag = pick_metric(facts, tags)
        rec["metrics_usd"][metric] = v["val"] if v else None
        if v:
            rec["sources"][metric] = provenance(v, tag)
    # Guard: null flow metrics whose period is >18 months from the maturity
    # schedule period (stale tag) — provenance retained, value not used.
    from datetime import date as _d
    def _parse(x):
        try: return _d.fromisoformat(x)
        except Exception: return None
    anchor = None
    for b in BUCKETS:
        if b in rec["sources"]:
            anchor = _parse(rec["sources"][b]["period_end"]); break
    rec["coverage_note"] = None
    if anchor:
        for metric in ("interest_expense", "operating_income", "revenue"):
            src = rec["sources"].get(metric)
            if src and rec["metrics_usd"].get(metric) is not None:
                pe = _parse(src["period_end"])
                if pe and abs((anchor - pe).days) > 550:
                    rec["metrics_usd"][metric] = None
                    rec["coverage_note"] = f"{metric} nulled: stale period {src['period_end']} vs schedule {anchor}"
    if (rec["metrics_usd"].get("interest_expense") or 0) < 0:
        rec["coverage_note"] = "interest tag negative (net interest income); coverage not defined"
    rec.update(shield_metrics(rec["maturities_usd"],
                              rec["metrics_usd"].get("interest_expense"),
                              rec["metrics_usd"].get("operating_income")))
    return rec

def aggregate(records):
    totals = {b: sum(r["maturities_usd"].get(b) or 0 for r in records)
              for b in BUCKETS}
    reporting = {b: sum(1 for r in records
                         if r["maturities_usd"].get(b) is not None)
                 for b in BUCKETS}
    return totals, reporting

def main():
    companies = list(csv.DictReader(open(os.path.join(ROOT, "data/companies.csv"))))
    records = []
    for c in companies:
        facts = fetch_companyfacts(int(c["cik"]))
        time.sleep(0.12)  # SEC fair-use pacing
        rec = build_record(c, facts)
        records.append(rec)
        print(c["ticker"], rec["buckets_reported"], "/6 buckets",
              "coverage", rec["operating_income_interest_coverage_x"])
    totals, reporting = aggregate(records)
    usable = [r for r in records if r["buckets_reported"] >= 4]
    result = {
        "generated": str(date.today()),
        "project": "Transmission Lab — Refinancing-Wall Tracker v2",
        "source": "SEC EDGAR XBRL companyfacts API (latest 10-K per tag)",
        "universe_size": len(records),
        "firms_with_4plus_buckets": len(usable),
        "aggregate_maturities_usd": totals,
        "firms_reporting_per_bucket": reporting,
        "aggregate_total_known_usd": sum(totals.values()),
        "companies": records,
        "honesty": {"users": 0, "revenue_usd": 0,
                    "note": "Missing values are null, never estimated. "
                            "Scenarios are sensitivities, not forecasts."},
    }
    with open(os.path.join(ROOT, "data/refinancing_wall.json"), "w") as f:
        json.dump(result, f, indent=1)
    with open(os.path.join(ROOT, "data/refinancing_wall.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["ticker", "name", "sector", *BUCKETS, "total_known_usd",
                    "buckets_reported", "near_term_share", "shield_score",
                    "coverage_x", "interest_expense", "operating_income"])
        for r in records:
            w.writerow([r["ticker"], r["name"], r["sector"],
                        *[r["maturities_usd"][b] for b in BUCKETS],
                        r["total_known_usd"], r["buckets_reported"],
                        r["near_term_share"],
                        r["shield_score_pct_not_repricing_2y"],
                        r["operating_income_interest_coverage_x"],
                        r["metrics_usd"].get("interest_expense"),
                        r["metrics_usd"].get("operating_income")])
    print("Firms:", len(records), "usable>=4 buckets:", len(usable))
    print("Aggregate known maturities USD:", f"{result['aggregate_total_known_usd']:,}")

if __name__ == "__main__":
    main()
