# Business Analytics Lab

**SQL · KPI engineering · Financial data integrity**

A new AI-assisted demonstration using an in-memory SQLite database and entirely synthetic orders. It illustrates the business-system and data-workflow interests on [Mehdi's website](https://mehditalebi.com/). No company CRM code, customer records, pricing or operational data is used.

## KPI contract

| Metric | Definition |
| :--- | :--- |
| Orders | Count of completed records in the half-open month range |
| Customers | Distinct customers in that currency and range |
| Revenue | Signed sum of integer minor units |
| Missing costs | Completed records with unknown cost |
| Gross profit | Revenue less cost only when every included cost is known; otherwise null |

Currencies are grouped independently. Integer minor units are preserved; the fixture uses USD and EUR, both with two decimal places. Pending and cancelled records are excluded. Negative adjustments are supported as signed records.

## Reproduce

```sh
python analytics.py
python -m unittest -v
```

Python 3.12+ with the standard SQLite module. The January demo has USD revenue of 20,000 minor units and gross profit of 7,000; EUR revenue is 9,000 and profit is unknown. These are fixture values, not commercial results.

## Limitations

This is a small analytics contract, not an accounting system. It does not model tax, exchange rates, payment timing, order revisions or audit authorization. The reporting query uses validated month parameters and grouped aggregation. Production systems need stronger schema controls, overflow handling, reconciliation, authorization and larger-scale tests.

## Real retail transaction analysis

The public-data pipeline streams UCI Online Retail's original workbook and checks its schema. It produces monthly gross sales, returns, net sales, invoice counts, observed customer activity, top markets and first-observed purchase cohorts. Monetary aggregation uses Decimal from source numeric representations. Missing customer IDs remain in financial totals but not customer metrics. Negative quantities represent returns; negative prices, nonintegral/zero quantities, invalid dates and positive cancellation rows are excluded and counted. Zero-price rows remain explicitly counted. No inferred costs, invented margins or customer-level outputs. The original workbook has no COGS field, so gross profit is unavailable. Months at dataset boundaries may be partial.

```sh
python -m pip install -r requirements-benchmarks.txt
python tools/dataio.py retail --out data/retail
python projects/business-analytics-lab/retail_benchmark.py data/retail/online-retail.zip --out results/retail.json
```

Run from repository root. Cohorts represent observed repeat purchasing, not verified acquisition or churn; offsets absent from the report have no observed active buyers. No cross-currency conversions.

[Data sources and reproducibility](../../DATA_SOURCES.md)

## Extended experiment

The extended benchmark adds aggregate recency/frequency business-rule segments, anchored to the last observed sale date. Recent means at most 90 days since last purchase; repeat means two or more distinct sale invoices. Gross sales (not net CLV) are summarized by segment. No personal customer IDs are exported.

See the [Benchmark Observatory](../../dashboard/) for interactive reports.

## Forecasting baseline

Run the additional monthly one-step-ahead rolling-origin backtest after generating the real-data report:

```sh
python projects/business-analytics-lab/forecast.py --report results/retail.json
```

It excludes both boundary months conservatively, checks month continuity, starts with three historical complete months, and compares last-month and trailing-three-month averages without using future observations. Reports fold-level predictions, MAE and WAPE. With only one year of observations, seasonal or production forecast claims are unwarranted.

## Additional evaluation

Run `python projects/business-analytics-lab/reconcile.py --report results/retail.json --csv results/monthly-kpis.csv` to reconcile exact Decimal totals and input row classifications before exporting aggregate monthly KPIs. No individual customer data are exported.

## Practical workflow

Run `python projects/business-analytics-lab/cohort_export.py results/retail.json --out results/cohorts.csv` for observed cohort rates at every elapsed month up to the dataset end. Missing activity within observed months is zero; future months are excluded and boundary months flagged. Rates use the rounded source aggregate; individual records are not exported.

## Release acceptance extensions

The shared dashboard now includes a selectable observed cohort table through the last dataset month, zero observed activity when absent, and no fabricated future rates. Boundary months may be partial.

## Deeper evaluation

RFM aggregates use fixed transparent bands for recency, distinct invoice frequency and gross positive-sale value. They are descriptive and exclude unknown customers; not profit, CLV or predicted churn.
