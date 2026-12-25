import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
from fetch_refinancing_wall import latest_annual

def test_latest_annual_picks_latest_10k():
    p = {"units": {"USD": [
        {"form": "10-K", "end": "2023-12-31", "val": 1, "filed": "2024-02-01"},
        {"form": "10-Q", "end": "2024-09-30", "val": 99, "filed": "2024-11-01"},
        {"form": "10-K", "end": "2024-12-31", "val": 2, "filed": "2025-02-01"}]}}
    assert latest_annual(p)["val"] == 2
    assert latest_annual(None) is None

def test_output_integrity():
    d = json.load(open(os.path.join(ROOT, "data/refinancing_wall.json")))
    assert len(d["companies"]) == 21
    for c in d["companies"]:
        known = [v for v in c["maturities_usd"].values() if v is not None]
        assert c["buckets_reported"] == len(known)
        if known: assert abs(c["total_known_usd"] - sum(known)) < 1
    assert abs(d["aggregate_total_known_usd"] - sum(d["aggregate_maturities_usd"].values())) < 1

if __name__ == "__main__":
    test_latest_annual_picks_latest_10k(); test_output_integrity(); print("ALL TESTS PASS")
