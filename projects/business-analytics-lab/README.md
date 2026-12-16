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
