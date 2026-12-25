#!/usr/bin/env python3
"""Auto-generate a one-page weekly brief from real tracker data.
Compares against data/previous_snapshot.json if present; otherwise
reports current findings only. Never invents changes."""
import json, os, statistics
from datetime import date
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bn = lambda v: "—" if v is None else f"${v/1e9:,.1f}bn"

def findings(d):
    cs = [c for c in d["companies"] if c["buckets_reported"] >= 4]
    agg = d["aggregate_maturities_usd"]
    near = agg["year_1"] + agg["year_2"]
    biggest = sorted(cs, key=lambda c: -(c["near_term_year1_2_usd"] or 0))[:5]
    exposed = sorted([c for c in cs if c["near_term_share"] is not None],
                     key=lambda c: -c["near_term_share"])[:5]
    shielded = sorted([c for c in cs if c["shield_score_pct_not_repricing_2y"] is not None],
                      key=lambda c: -c["shield_score_pct_not_repricing_2y"])[:5]
    cov = [c["operating_income_interest_coverage_x"] for c in cs
           if c["operating_income_interest_coverage_x"]]
    sectors = {}
    for c in cs:
        sectors[c["sector"]] = sectors.get(c["sector"], 0) + (c["near_term_year1_2_usd"] or 0)
    return cs, agg, near, biggest, exposed, shielded, cov, sectors

def main(number=1):
    d = json.load(open(os.path.join(ROOT, "data/refinancing_wall.json")))
    cs, agg, near, biggest, exposed, shielded, cov, sectors = findings(d)
    prev_path = os.path.join(ROOT, "data/previous_snapshot.json")
    change = "First v2 brief — no previous snapshot, so no week-on-week change is claimed."
    if os.path.exists(prev_path):
        p = json.load(open(prev_path))
        pa = p["aggregate_maturities_usd"]
        change = (f"Aggregate known maturities {bn(p['aggregate_total_known_usd'])} → "
                  f"{bn(d['aggregate_total_known_usd'])}; Year 1–2 wall "
                  f"{bn(pa['year_1']+pa['year_2'])} → {bn(near)} "
                  f"(snapshot {p['generated']} → {d['generated']}).")
    lines = [
        f"# Transmission Lab — Brief #{number} ({date.today()})",
        "",
        f"**Headline:** {bn(near)} of known long-term debt matures within two years "
        f"across {len(cs)} large US firms reporting 4+ maturity buckets "
        f"(universe {d['universe_size']}, aggregate known {bn(d['aggregate_total_known_usd'])}). "
        f"That is the slice of corporate debt that reprices first when rates move.",
        "",
        f"**What changed:** {change}",
        "",
        "**Biggest near-term walls (Year 1–2):** " + "; ".join(
            f"{c['ticker']} {bn(c['near_term_year1_2_usd'])}" for c in biggest) + ".",
        "",
        "**Most exposed (near-term share of known debt):** " + "; ".join(
            f"{c['ticker']} {100*c['near_term_share']:.0f}%" for c in exposed) + ".",
        "",
        "**Most shielded (shield score = % not repricing in 2y):** " + "; ".join(
            f"{c['ticker']} {c['shield_score_pct_not_repricing_2y']:.0f}" for c in shielded) + ".",
        "",
        f"**Coverage:** median operating-income/interest coverage "
        f"{statistics.median(cov):.1f}× across {len(cov)} firms reporting both. "
        f"A +200bps refinancing shock on the Year 1–2 wall adds "
        f"{bn(near*0.02)}/yr in interest — sensitivity, not forecast "
        f"(full refinancing, no repayment/hedging).",
        "",
        "**Sector concentration of the near-term wall:** " + "; ".join(
            f"{s} {bn(v)}" for s, v in sorted(sectors.items(), key=lambda x: -x[1])[:4]) + ".",
        "",
        "**Mechanism:** Rate hikes reach interest expense only at maturity. "
        "Firms with high shield scores bought time when money was cheap; "
        "the wall is where monetary policy finally bites.",
        "",
        "*Source: SEC EDGAR XBRL companyfacts, latest 10-K per tag, accession "
        "numbers in data/refinancing_wall.json. Missing buckets are null, never "
        "estimated. Fiscal year-ends differ. Research, not investment advice. "
        "Users 0, revenue $0 — evidence, not claims.*",
    ]
    out = os.path.join(ROOT, f"briefs/brief-{number:02d}-{date.today()}.md")
    open(out, "w").write("\n".join(lines) + "\n")
    print("wrote", out)

if __name__ == "__main__":
    main()
