# Brief #0 — Why I built a refinancing-wall tracker
Central banks moved rates fast. Corporate interest expense did not — because fixed-rate debt only reprices at maturity. My paper *The Maturity Shield Effect* measured that lag once. This tracker measures it continuously.
Method: 21 large US firms; SEC EDGAR XBRL maturity buckets (Year 1–5, thereafter) from latest 10-K; every value sourced to accession number; missing buckets reported missing; +200bps shock is a labelled sensitivity scenario assuming full refinancing, no repayment or hedging — not a forecast.
Limitations: XBRL tagging is incomplete for some firms; fiscal years differ; cash, revolvers, floating-rate share and hedges are not in this MVP. Corrections will be logged publicly.
— Gunraj Singh Anand, independent student researcher, Delhi. Not investment advice.
