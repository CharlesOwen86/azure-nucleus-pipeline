"""Synapse Analytics stand-in: gold CSVs queried with the stdlib sqlite engine."""

from __future__ import annotations

import csv
import sqlite3
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from nucleus.settings import Settings, load_settings

GOLD_TABLES = {
    "dim_customer": "dim_customer.csv",
    "dim_product": "dim_product.csv",
    "fact_orders": "fact_orders.csv",
    "daily_sales": "daily_sales.csv",
}

PBI_REVENUE_SQL = """
SELECT
    p.category,
    COUNT(*) AS order_lines,
    SUM(f.qty) AS units,
    ROUND(SUM(f.line_amount), 2) AS revenue
FROM fact_orders AS f
JOIN dim_product AS p ON p.product_id = f.product_id
GROUP BY p.category
ORDER BY revenue DESC
"""

PBI_COUNTRY_SQL = """
SELECT
    c.country,
    COUNT(DISTINCT f.order_id) AS orders,
    ROUND(SUM(f.line_amount), 2) AS revenue
FROM fact_orders AS f
JOIN dim_customer AS c ON c.customer_id = f.customer_id
GROUP BY c.country
ORDER BY revenue DESC
"""


def _load_csv(conn: sqlite3.Connection, table: str, path: Path) -> None:
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        rows = list(reader)
        if not reader.fieldnames:
            raise ValueError(f"{path} has no header")
        columns = list(reader.fieldnames)
    col_sql = ", ".join(f'"{name}" TEXT' for name in columns)
    conn.execute(f'CREATE TABLE "{table}" ({col_sql})')
    if not rows:
        return
    placeholders = ", ".join("?" for _ in columns)
    conn.executemany(
        f'INSERT INTO "{table}" VALUES ({placeholders})',
        [tuple(row.get(name, "") for name in columns) for row in rows],
    )


def connect_gold(gold_dir: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    for table, filename in GOLD_TABLES.items():
        path = gold_dir / filename
        if not path.is_file():
            raise FileNotFoundError(path)
        _load_csv(conn, table, path)
    return conn


def query_gold(sql: str, settings: Settings | None = None) -> list[dict[str, Any]]:
    cfg = settings or load_settings()
    gold = cfg.gold_dir / f"dt={cfg.load_date}"
    conn = connect_gold(gold)
    try:
        cursor = conn.execute(sql)
        columns: Sequence[str] = [item[0] for item in cursor.description]
        return [dict(zip(columns, row, strict=True)) for row in cursor.fetchall()]
    finally:
        conn.close()


def powerbi_dataset(settings: Settings | None = None) -> dict[str, list[dict[str, Any]]]:
    return {
        "revenue_by_category": query_gold(PBI_REVENUE_SQL, settings),
        "revenue_by_country": query_gold(PBI_COUNTRY_SQL, settings),
    }
