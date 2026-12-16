"""Synthetic commerce KPI example using SQLite and integer minor units."""
import sqlite3

SCHEMA = """
CREATE TABLE orders (
    id TEXT PRIMARY KEY NOT NULL,
    customer TEXT NOT NULL,
    period TEXT NOT NULL,
    currency TEXT NOT NULL,
    revenue INTEGER NOT NULL CHECK(typeof(revenue)='integer'),
    cost INTEGER CHECK(cost IS NULL OR typeof(cost)='integer'),
    status TEXT NOT NULL CHECK(status IN ('completed','pending','cancelled'))
);
"""

QUERY = """
SELECT currency,
       COUNT(*) AS order_count,
       COUNT(DISTINCT customer) AS customers,
       SUM(revenue) AS revenue_minor,
       SUM(CASE WHEN cost IS NULL THEN 1 ELSE 0 END) AS missing_costs,
       CASE WHEN COUNT(cost) = COUNT(*) THEN SUM(revenue - cost) END AS gross_profit_minor
FROM orders
WHERE status = 'completed' AND period >= ? AND period < ?
GROUP BY currency
ORDER BY currency
"""

FIXTURE = [
    ("o1", "c1", "2026-01", "USD", 12500, 8000, "completed"),
    ("o2", "c1", "2026-01", "USD", 7500, 5000, "completed"),
    ("o3", "c2", "2026-01", "EUR", 9000, None, "completed"),
    ("o4", "c3", "2026-01", "USD", 50000, 10000, "pending"),
    ("o5", "c2", "2026-02", "EUR", 3000, 2000, "completed"),
]


def connection() -> sqlite3.Connection:
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def report(db: sqlite3.Connection, start: str, end: str) -> list[dict]:
    from datetime import date
    for value in (start, end):
        if len(value) != 7 or date.fromisoformat(value + "-01").isoformat()[:7] != value:
            raise ValueError("Periods must use YYYY-MM")
    if start >= end:
        raise ValueError("End period must follow start period")
    return [dict(row) for row in db.execute(QUERY, (start, end))]


if __name__ == "__main__":
    import json
    from contextlib import closing
    with closing(connection()) as db:
        db.executemany("INSERT INTO orders VALUES (?,?,?,?,?,?,?)", FIXTURE)
        print(json.dumps(report(db, "2026-01", "2026-02"), indent=2))
