from __future__ import annotations

import csv
from pathlib import Path


def _header(path: Path) -> list[str]:
    with path.open(encoding="utf-8", newline="") as handle:
        return next(csv.reader(handle))


def test_onprem_csv_headers(project_root: Path) -> None:
    onprem = project_root / "data" / "onprem"
    assert _header(onprem / "customers.csv") == [
        "customer_id",
        "full_name",
        "email",
        "city",
        "country",
        "signup_date",
    ]
    assert _header(onprem / "products.csv") == [
        "product_id",
        "sku",
        "product_name",
        "category",
        "unit_price",
        "active",
    ]
    assert _header(onprem / "orders.csv") == [
        "order_id",
        "order_date",
        "customer_id",
        "product_id",
        "qty",
        "unit_price",
        "discount",
        "channel",
    ]


def test_onprem_orders_include_known_dirt(project_root: Path) -> None:
    text = (project_root / "data" / "onprem" / "orders.csv").read_text(encoding="utf-8")
    assert "O1002,2026-03-01,C002,P02,2,149.50,0.10,web" in text
    assert text.count("O1002,") == 2
    assert ",C005,P01,,189.00,0,web" in text
    assert ",-1,22.00,0,store" in text
    assert "03/02/2026" in text
