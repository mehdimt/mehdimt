# Retail Business Intelligence Lab

**Financial integrity · Customer analytics · RFM · Forecasting · SQL**

An AI-assisted public-data analytics pipeline on UCI Online Retail, with exact monetary reconciliation and an interactive aggregate dashboard.

[Verified interactive release](https://github.com/mehdimt/mehdimt/actions/runs/49796801544) · [Evaluation](../../EVALUATION.md) · [Data sources](../../DATA_SOURCES.md) · [All projects](../../README.md)

## Measured evidence

541,909 input rows; 541,907 accepted; 4,339 identified purchasing customers; 2,704 buyers active in multiple months. Last-month forecast WAPE 18.15% over eight rolling-origin folds. Repeat-month activity is observed behavior, not a validated churn or acquisition rate.

## Architecture and evaluation

Public workbook → schema and row validation → Decimal aggregation → exact gross/returns/net reconciliation → monthly KPIs, RFM, cohorts and rolling forecasts. Negative quantities represent returns. Invalid rows are counted; zero-price rows remain explicit. Unknown customer IDs stay in financial totals but not customer analytics. RFM uses fixed transparent bands. Forecasts exclude boundary months and use past data only.

## Reproduce from the repository root

Python 3.12; see [shared setup](../../REPRODUCE.md).

```sh
python -m pip install -r requirements-benchmarks.txt
python tools/dataio.py retail --out data/retail
python projects/business-analytics-lab/retail_benchmark.py data/retail/online-retail.zip --out results/retail.json
python projects/business-analytics-lab/forecast.py --report results/retail.json
python projects/business-analytics-lab/reconcile.py --report results/retail.json --csv results/monthly-kpis.csv
python projects/business-analytics-lab/cohort_export.py results/retail.json --out results/cohorts.csv
python -m unittest discover -s projects/business-analytics-lab -v
```

## Try the project

Inspect aggregate CSVs and the [observatory](../../dashboard/) for monthly KPIs, observed cohorts, RFM and forecast comparisons. The original SQLite example is a separate synthetic contract: integer minor units, separate currencies, unknown profit when cost is missing.

## Implementation

| File | Role |
| :--- | :--- |
| [retail_benchmark.py](retail_benchmark.py) | Streaming validation and aggregation |
| [reconcile.py](reconcile.py) | Exact reconciliation and CSV |
| [rfm.py](rfm.py) | Customer bands |
| [cohort_export.py](cohort_export.py) | Observed activity export |
| [forecast.py](forecast.py) | Time-aware backtest |
| [analytics.py](analytics.py) | Synthetic SQL KPI contract |

## Limitations and attribution

[UCI Online Retail](https://archive.ics.uci.edu/dataset/352/online+retail), Chen (2015), CC BY 4.0, DOI 10.24432/C5BW33. Cost of goods is absent, so real gross profit is unavailable. No individual customer identifiers, predicted churn or CLV are published. One year of observations cannot establish long-term seasonal forecasting or a production SLA. No private CRM data is used.
