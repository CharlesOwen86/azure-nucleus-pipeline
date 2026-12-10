from __future__ import annotations

from nucleus.transform import (
    clean_customer,
    clean_order,
    clean_product,
    normalize_country,
    parse_date,
    transform_bronze,
)


def test_normalize_country_and_dates() -> None:
    assert normalize_country(" USA ") == "US"
    assert normalize_country("United Kingdom") == "GB"
    assert parse_date("2026-03-02").isoformat() == "2026-03-02"
    assert parse_date("03/02/2026").isoformat() == "2026-03-02"
    assert parse_date("nope") is None


def test_clean_customer_rejects_blank_name() -> None:
    row, reason = clean_customer(
        {
            "customer_id": "C006",
            "full_name": "  ",
            "email": "ghost@example.com",
            "city": "Dublin",
            "country": "Ireland",
            "signup_date": "2024-05-01",
        }
    )
    assert row is None
    assert reason == "missing_name"


def test_clean_product_inactive_still_kept() -> None:
    row, reason = clean_product(
        {
            "product_id": "P05",
            "sku": "HL-LAMP",
            "product_name": "Glowstick Lantern",
            "category": "Lighting",
            "unit_price": "22.00",
            "active": "N",
        }
    )
    assert reason is None
    assert row is not None
    assert row["active"] is False


def test_clean_order_rejects_bad_numeric() -> None:
    products = {"P01": {"sku": "X", "category": "Camping"}}
    row, reason = clean_order(
        {
            "order_id": "O1006",
            "order_date": "2026-03-03",
            "customer_id": "C001",
            "product_id": "P01",
            "qty": "",
            "unit_price": "189.00",
            "discount": "0",
            "channel": "web",
        },
        customers={"C001"},
        products=products,
    )
    assert row is None
    assert reason == "bad_numeric"


def test_transform_sample_lake(settings) -> None:
    from nucleus.ingest import ingest_onprem

    ingest_onprem(settings)
    result = transform_bronze(settings)
    assert result.stats.reasons["missing_name"] == 1
    assert result.stats.reasons["bad_numeric"] == 1
    assert result.stats.reasons["non_positive_qty"] == 1
    assert result.stats.reasons["unknown_customer"] == 1
    assert {row["customer_id"] for row in result.customers} == {"C001", "C002", "C003", "C004", "C005"}
    assert {row["country"] for row in result.customers} <= {"US", "GB", "VN", "CA"}
    order_ids = {row["order_id"] for row in result.orders}
    assert order_ids == {"O1001", "O1002", "O1003", "O1004", "O1005", "O1008", "O1009", "O1011"}
    assert all(row["line_amount"] > 0 for row in result.orders)
    o1002 = next(row for row in result.orders if row["order_id"] == "O1002")
    assert o1002["line_amount"] == 269.1
    assert (result.gold_dir / "fact_orders.csv").is_file()
    assert (result.gold_dir / "daily_sales.csv").is_file()
    assert result.stats.reject_rate < settings.max_reject_rate
