import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
from transmission_lab import latest_annual, shield_metrics, aggregate, BUCKETS

def facts(rows):
    return {"facts": {"us-gaap": {"TagX": {"units": {"USD": rows}}}}}

def test_latest_annual_picks_latest_10k():
    f = facts([{"form": "10-K", "end": "2023-12-31", "val": 1, "filed": "2024-02-01"},
               {"form": "10-Q", "end": "2025-09-30", "val": 99, "filed": "2025-11-01"},
               {"form": "10-K", "end": "2024-12-31", "val": 2, "filed": "2025-02-01"}])
    assert latest_annual(f, "TagX")["val"] == 2
    assert latest_annual(f, "Missing") is None
    assert latest_annual(None, "TagX") is None

def test_shield_metrics_math():
    m = {"year_1": 10, "year_2": 10, "year_3": 20, "year_4": 20,
         "year_5": 20, "after_year_5": 20}
    r = shield_metrics(m, interest=5, op_income=50)
    assert r["total_known_usd"] == 100 and r["buckets_reported"] == 6
    assert r["near_term_share"] == 0.2
    assert r["shield_score_pct_not_repricing_2y"] == 80.0
    assert r["operating_income_interest_coverage_x"] == 10.0
    assert r["scenarios"]["plus_200bps"]["extra_annual_interest_on_year1_2_usd"] == 0  # 20*2% rounds
    r2 = shield_metrics({b: 10**9 for b in BUCKETS}, 10**8, 10**9)
    assert r2["scenarios"]["plus_100bps"]["extra_annual_interest_on_year1_2_usd"] == 20_000_000
    assert r2["scenarios"]["plus_300bps"]["extra_annual_interest_on_year1_2_usd"] == 60_000_000

def test_missing_never_estimated():
    r = shield_metrics({b: None for b in BUCKETS}, None, None)
    assert r["total_known_usd"] is None and r["near_term_share"] is None
    assert r["scenarios"]["plus_200bps"]["extra_annual_interest_on_year1_2_usd"] is None

def test_aggregate():
    recs = [{"maturities_usd": {b: 1 for b in BUCKETS}},
            {"maturities_usd": {b: None for b in BUCKETS}}]
    totals, reporting = aggregate(recs)
    assert totals["year_1"] == 1 and reporting["year_1"] == 1

def test_output_integrity():
    d = json.load(open(os.path.join(ROOT, "data/refinancing_wall.json")))
    assert d["universe_size"] == len(d["companies"]) >= 50
    assert d["firms_with_4plus_buckets"] >= 40
    for c in d["companies"]:
        known = [v for v in c["maturities_usd"].values() if v is not None]
        assert c["buckets_reported"] == len(known)
        if known:
            assert abs(c["total_known_usd"] - sum(known)) < 1
            assert 0 <= c["near_term_share"] <= 1
        for k, s in c["sources"].items():
            assert s["form"] == "10-K" and s["accession"] and s["period_end"]
    assert abs(d["aggregate_total_known_usd"]
               - sum(d["aggregate_maturities_usd"].values())) < 1
    assert d["honesty"]["users"] == 0 and d["honesty"]["revenue_usd"] == 0

if __name__ == "__main__":
    test_latest_annual_picks_latest_10k(); test_shield_metrics_math()
    test_missing_never_estimated(); test_aggregate(); test_output_integrity()
    print("ALL TESTS PASS (5 tests)")
