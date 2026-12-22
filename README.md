# Three Baskets — a relative-momentum strategy for the Turkish investor

AD 49F Data and Decisions, term project ("Build Your Own Investing Algorithm"), December 2026.

**Question.** When should a Turkish investor *not* hold Turkish equities?
We compare three baskets a Turkish saver really chooses between: the BIST 100 index, US dollars, and the lira money market.

**Final rule (v7, frozen 22.12.2026).** At each month-end, compare the last 63 trading days' return (in USD) of
BIST 100, USD cash and a lira money-market fund proxy. Hold 100% of the best one from the next trading day.
No other parameters. Costs: 0.10% per change in BIST weight, 0.20% per change in USD weight.

All results are in US dollars after costs, risk-free rate = 0. Simulated only — not investment advice.

## Main results

| | Sharpe v7 | Sharpe index | Max DD v7 | Max DD index |
|---|---|---|---|---|
| Turkey 2005–2015 (design) | 0.13 | 0.19 | −63% | −75% |
| Turkey 2016–2025 (test) | 0.15 | 0.18 | −46% | −62% |
| Turkey full period | 0.14 | 0.18 | −76% | −76% |
| Brazil 2006–2025 (final test, frozen rule, raw data) | 0.31 | 0.25 | −51% | −80% |

v7 does not earn more than BIST in Turkey; its value is smaller losses after 2016. The trend-following
versions v0–v6 all had negative out-of-sample Sharpe (−0.18 to −0.42) — see `docs/04_deneme_kaydi.md`.

## Repository layout

```
data/raw/            bist_usdtry.csv (Yahoo: XU100.IS, USDTRY=X), brazil.csv (^BVSP, BRL=X, Selic from BCB SGS 11)
data/clean.csv       cleaned BIST/FX series (src/pipeline.py)
src/
  pipeline.py        load raw data, fix 2020 redenomination, build xu100_usd
  backtest.py        backtest engine (lag >= 1 enforced, costs) and metrics
  rates.py           TCMB policy-rate history -> lira money-market daily returns (minus 1% fee)
  strategy_v2.py     trend versions v0–v6 (graded position, FX stress, MMF refuge, weekly, rate regime)
  run_all.py, run_ablation.py, final_results.py   v0–v6 results and ablation
  momentum_v7.py     FINAL strategy v7 (relative momentum)
  brazil_test.py     final out-of-country test
  v7_checks.py       post-freeze checks: dividends, cost x0/x2/x3, two-day lag
  sim_2025.py        2025 simulation (100,000 TL)
  final_figures_en.py  figures used in the report and slides
  export_dashboard.py  CSV files used by the dashboard
tests/test_sanity.py six hand-computed checks of the engine (all pass)
docs/                specs written before testing (01–03) and the trial log (04); Turkish
results/             JSON outputs and figures (results/figures/*.png)
dashboard/           CSV data behind the dashboard and its page source (the page needs its hosting runtime,
                     so it does not open locally: see deliverables/Three_Baskets_Dashboard.pdf)
```

## How to reproduce

```bash
pip install -r requirements.txt
python src/pipeline.py          # data/raw -> data/clean.csv
python tests/test_sanity.py     # engine checks
python src/final_results.py     # v0–v6 tables
python src/brazil_test.py       # Brazil test (raw FX data, headline)
CLEAN_FX=1 python src/brazil_test.py   # sensitivity: bad FX prints repaired
python src/v7_checks.py         # robustness checks
python src/final_figures_en.py  # figures + results/v7_final.json
python src/export_dashboard.py  # dashboard CSVs
```

Raw data was downloaded with `yfinance` (Yahoo Finance) and the Banco Central do Brasil SGS API;
TCMB rates are typed in `src/rates.py` from the TCMB website.

## Limitations

XU100 is a price index (no dividends), which flatters v7 relative to buy & hold; the money-market return is a proxy;
about 33 configurations were tried in Turkey, all logged; Brazil FX data (BRL=X) has some bad prints.

## Assumptions worth knowing

- **Brazil test and data cleaning.** The headline Brazil result uses the raw FX series, so no future data can enter
  the test. The main test was run once with the frozen rule; afterwards we checked sensitivity to repairing bad FX
  prints with a 5-day *centred* median (`CLEAN_FX=1`). That repair looks two days ahead, so it is only a sensitivity
  check: full-period Sharpe 0.32 instead of 0.31, same conclusion. A past-only (trailing) filter was tried and
  rejected because it flagged 778 days, i.e. it removed genuine FX moves.
- **Starting cost.** Both v7 and buy & hold start already invested, with no entry cost. The first purchase
  (at most 0.30%, once in 20 years) is therefore not charged to either side; switches after that are charged.
- **Costs.** 0.10% per change in BIST weight, 0.20% per change in USD weight; money-market switches pay only the
  stock or FX leg they touch.

## Deliverables

- `deliverables/Three_Baskets_Report.docx` / `.pdf` — final report
- `deliverables/Three_Baskets_Slides.pptx` — 10-minute presentation (speaker notes included)
- `deliverables/Three_Baskets_Dashboard.pdf` — results dashboard (Turkey and Brazil curves, drawdowns, period table,
  versions, crises, allocation, 2025 simulation). Its data: `python src/export_dashboard.py` writes the CSVs in `dashboard/`

