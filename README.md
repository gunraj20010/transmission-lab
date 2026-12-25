# Transmission Lab v3 — US Wall · India Transmission · Delhi Basket

**One niche:** how price and interest-rate changes actually travel through
markets — with lags, frictions and uneven incidence. Three datasets, one
question, at three scales:

1. **US Refinancing Wall** — maturity buckets (Year 1–5, thereafter) for large
   US firms from SEC EDGAR XBRL, latest 10-K per tag, provenance per value.
   Headline excludes financials. Missing = missing, never estimated.
2. **India Transmission** — RBI-published pass-through (Annual Report 2024–25
   Table III.3): repo +250bps in tightening, outstanding-loan rates +115bps
   (46%). Indian corporate maturities: manual-entry template
   (`data/india_corporate_template.csv`), annual-report sourced with page
   reference and verified flag — no scraping in breach of terms, no invented
   values. Sample entry begins Jan 2027; until then this module claims only
   the RBI table.
3. **MarketLab Delhi Youth Price Index** — 40-item basket
   (`data/basket.csv`), weekly entry template with evidence field, Laspeyres
   index calculator + source-dispersion measure (`src/marketlab.py`).
   Dashboard chart is **DEMO synthetic data** until real collection starts;
   first claimable result after 12 real weeks.

Built by **Gunraj Singh Anand**, independent student research.
**Guidance: Adam Solomon** (no co-authorship, no institutional endorsement
claimed). Companion working paper *The Maturity Shield Effect*,
DOI [10.5281/zenodo.25628311](https://doi.org/10.5281/zenodo.25628311)
(not peer reviewed). Research, not investment advice.
**Users claimed: 0. Revenue: $0.** Evidence first, claims later.

## Run (Python 3 stdlib only, open-source, no API key)
```bash
python3 src/us_wall.py            # refresh US data from SEC EDGAR
python3 src/india_transmission.py # RBI pass-through table -> JSON
python3 src/marketlab.py          # basket + templates + demo index
python3 src/build_dashboard.py    # rebuild index.html
python3 tests/test_v3.py          # 7 tests
```

## Weekly rhythm (3 hrs/week, grades/SAT senior)
Fetch + brief (30m) · Delhi basket collection with evidence (60m) ·
India corporate entry, 2 firms/week sourced (45m) · publish + log (45m).

## Interview defence
Why outstanding-book pass-through (46%) trails fresh loans (72%); why deposit
rates rose during the pause; shield score; missing-data policy; what would
falsify the mechanism; Adam Solomon's exact role (guidance).

Licence: MIT. Data: SEC EDGAR + RBI public publications; Delhi prices manual
collection with evidence. AI assistance disclosed where required.
