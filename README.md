# Transmission Lab — The Refinancing Wall

**One niche:** how price and interest-rate changes actually travel through
markets — with lags. When the central bank hikes, corporate interest bills
don't move until debt matures. This project measures that lag, live, from
primary filings.

**What it is:** maturity schedules (Year 1–5 and thereafter), shield scores,
interest coverage and +100/+200/+300bps refinancing-shock sensitivities for a
large-cap US universe, pulled from SEC EDGAR XBRL companyfacts (latest 10-K
per tag). Every value carries form / period-end / filed date / accession
number. Missing is null, never estimated.

Built by **Gunraj Singh Anand** as an independent student research project —
the living dataset behind *The Maturity Shield Effect* (unpublished working
paper; advisor listed as Adam Solomon, Assistant Professor at NYU Stern — no
NYU endorsement implied). Research, not investment advice.
**Users: 0 claimed. Revenue: $0.** Evidence first, claims later.

## Why this differentiates

Most student finance profiles claim interest. This one publishes a dataset
nobody else in the applicant pool maintains: a weekly-updated, fully sourced
refinancing wall. Time-series data is the moat — it cannot be backfilled the
month before applications.

## Run it (open-source, Python 3 stdlib only, no API key)

```bash
python3 src/transmission_lab.py     # refresh data/ from SEC EDGAR
python3 src/build_dashboard.py      # rebuild index.html
python3 src/generate_brief.py       # auto one-page brief from real data
python3 tests/test_transmission_lab.py
open index.html
```

Dashboard: search, sector filter, sortable columns, shock-scenario toggle,
click any firm for full provenance, CSV/JSON export. No CDN, works offline.

## Metrics, defined honestly

- **Shield score** = % of known maturities *not* repricing within 2 years.
- **Near-term share** = Year 1–2 maturities ÷ total known maturities.
- **Coverage** = operating income ÷ interest expense (latest 10-K).
- **Weighted maturity** assumes after-Year-5 bucket = 8 years (labelled).
- **Shock** = extra annual interest if Year 1–2 debt refinanced at
  +100/200/300bps. Sensitivity, not forecast: no repayment, hedging, fees,
  or mix change.
- **Limits:** fiscal year-ends differ (cross-section, not single-date
  snapshot); XBRL tagging is incomplete for some firms; cash, floating-rate
  share and hedges are not yet netted. All stated on the dashboard.

## Weekly rhythm (3 hrs/week cap, grades/SAT senior)

1. Run fetch + brief generator (15 min). 2. Edit brief into own voice, add
one mechanism insight (60 min). 3. Publish brief + dashboard link (30 min).
4. One outreach/feedback action (45 min). 5. Evidence log (30 min).

## Interview defence — be able to answer cold

- Why does debt only reprice at maturity? What is the shield score?
- Sample construction: why these firms, why latest 10-K, what's missing?
- Three biggest limitations (year-ends, tagging, hedges/cash).
- What would falsify the mechanism? (Interest expense rising in lockstep
  with policy rates regardless of maturity profile.)
- Adam Solomon's exact role — stated precisely, no implied endorsement.

## Evidence metrics (the only numbers that may be claimed)

Weeks of snapshots, briefs published (links), firms/buckets covered,
corrections issued, dashboard/repo views if reliably measured, subscribers
if any. Targets are not achievements.

Licence: MIT. Data: SEC EDGAR public filings. AI assistance disclosed where
required; analysis and final writing are Gunraj's.
