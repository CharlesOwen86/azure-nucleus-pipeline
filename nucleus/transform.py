"""Databricks-shaped cleaning: bronze CSVs -> silver rows -> gold star tables."""

from __future__ import annotations

import csv
from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path
from typing import Any

from nucleus.ingest import bronze_partition
from nucleus.settings import Settings, load_settings

COUNTRY_MAP = {
    "usa": "US",
    "us": "US",
    "united states": "US",
    "united kingdom": "GB",
    "uk": "GB",
    "gb": "GB",
    "canada": "CA",
    "ca": "CA",
    "vietnam": "VN",
    "vn": "VN",
    "ireland": "IE",
    "ie": "IE",
}

DATE_FORMATS = ("%Y-%m-%d", "%m/%d/%Y", "%d/%m/%Y")


@dataclass
class TransformStats:
    accepted: int = 0
    rejected: int = 0
    reasons: dict[str, int] = field(default_factory=dict)

    @property
    def reject_rate(self) -> float:
        total = self.accepted + self.rejected
        return 0.0 if total == 0 else self.rejected / total

    def bump(self, reason: str) -> None:
        self.rejected += 1
        self.reasons[reason] = self.reasons.get(reason, 0) + 1


@dataclass(frozen=True)
class TransformResult:
    stats: TransformStats
    customers: list[dict[str, Any]]
    products: list[dict[str, Any]]
    orders: list[dict[str, Any]]
    daily_sales: list[dict[str, Any]]
    silver_dir: Path
    gold_dir: Path


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def _write_csv(path: Path, rows: list[dict[str, Any]], fieldnames: Iterable[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    names = list(fieldnames)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=names)
        writer.writeheader()
        for row in rows:
            writer.writerow({key: row.get(key, "") for key in names})


def parse_date(value: str | None) -> date | None:
    text = (value or "").strip()
    if not text:
        return None
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            continue
    return None


def normalize_country(value: str | None) -> str | None:
    key = (value or "").strip().lower()
    if not key:
        return None
    return COUNTRY_MAP.get(key)


def clean_customer(raw: dict[str, str]) -> tuple[dict[str, Any] | None, str | None]:
    customer_id = (raw.get("customer_id") or "").strip()
    if not customer_id:
        return None, "missing_customer_id"
    name = (raw.get("full_name") or "").strip()
    if not name:
        return None, "missing_name"
    country = normalize_country(raw.get("country"))
    if country is None:
        return None, "bad_country"
    signup = parse_date(raw.get("signup_date"))
    if signup is None:
        return None, "bad_signup_date"
    email = (raw.get("email") or "").strip().lower()
    if "@" not in email:
        return None, "bad_email"
    return {
        "customer_id": customer_id,
        "full_name": name,
        "email": email,
        "city": (raw.get("city") or "").strip(),
        "country": country,
        "signup_date": signup.isoformat(),
    }, None


def clean_product(raw: dict[str, str]) -> tuple[dict[str, Any] | None, str | None]:
    product_id = (raw.get("product_id") or "").strip()
    sku = (raw.get("sku") or "").strip()
    name = (raw.get("product_name") or "").strip()
    if not product_id:
        return None, "missing_product_id"
    if not sku or not name:
        return None, "missing_product_fields"
    try:
        price = float(raw.get("unit_price") or "")
    except ValueError:
        return None, "bad_product_price"
    if price < 0:
        return None, "negative_product_price"
    active_raw = (raw.get("active") or "Y").strip().upper()
    return {
        "product_id": product_id,
        "sku": sku,
        "product_name": name,
        "category": (raw.get("category") or "").strip(),
        "unit_price": round(price, 2),
        "active": active_raw in {"Y", "YES", "TRUE", "1"},
    }, None


def clean_order(
    raw: dict[str, str],
    *,
    customers: set[str],
    products: dict[str, dict[str, Any]],
) -> tuple[dict[str, Any] | None, str | None]:
    order_id = (raw.get("order_id") or "").strip()
    if not order_id:
        return None, "missing_order_id"
    order_date = parse_date(raw.get("order_date"))
    if order_date is None:
        return None, "bad_order_date"
    customer_id = (raw.get("customer_id") or "").strip()
    product_id = (raw.get("product_id") or "").strip()
    if customer_id not in customers:
        return None, "unknown_customer"
    if product_id not in products:
        return None, "unknown_product"
    qty_raw = (raw.get("qty") or "").strip()
    price_raw = (raw.get("unit_price") or "").strip()
    discount_raw = (raw.get("discount") or "0").strip() or "0"
    try:
        qty = int(qty_raw)
        unit_price = float(price_raw)
        discount = float(discount_raw)
    except ValueError:
        return None, "bad_numeric"
    if qty <= 0:
        return None, "non_positive_qty"
    if unit_price < 0:
        return None, "negative_price"
    if discount < 0 or discount >= 1:
        return None, "bad_discount"
    line_amount = round(qty * unit_price * (1.0 - discount), 2)
    channel = (raw.get("channel") or "unknown").strip().lower()
    return {
        "order_id": order_id,
        "order_date": order_date.isoformat(),
        "customer_id": customer_id,
        "product_id": product_id,
        "qty": qty,
        "unit_price": round(unit_price, 2),
        "discount": discount,
        "line_amount": line_amount,
        "channel": channel,
        "sku": products[product_id]["sku"],
        "category": products[product_id]["category"],
    }, None


def _dedupe(rows: list[dict[str, Any]], keys: tuple[str, ...]) -> list[dict[str, Any]]:
    seen: set[tuple[Any, ...]] = set()
    out: list[dict[str, Any]] = []
    for row in rows:
        stamp = tuple(row[key] for key in keys)
        if stamp in seen:
            continue
        seen.add(stamp)
        out.append(row)
    return out


def rollup_daily_sales(orders: list[dict[str, Any]]) -> list[dict[str, Any]]:
    buckets: dict[tuple[str, str], dict[str, Any]] = {}
    for row in orders:
        key = (row["order_date"], row["category"])
        bucket = buckets.setdefault(
            key,
            {
                "order_date": row["order_date"],
                "category": row["category"],
                "order_count": 0,
                "units": 0,
                "revenue": 0.0,
            },
        )
        bucket["order_count"] += 1
        bucket["units"] += int(row["qty"])
        bucket["revenue"] = round(bucket["revenue"] + float(row["line_amount"]), 2)
    return sorted(buckets.values(), key=lambda item: (item["order_date"], item["category"]))


def transform_bronze(settings: Settings | None = None) -> TransformResult:
    cfg = settings or load_settings()
    source = bronze_partition(cfg)
    stats = TransformStats()

    customers: list[dict[str, Any]] = []
    for raw in _read_csv(source / "customers.csv"):
        row, reason = clean_customer(raw)
        if row is None:
            stats.bump(reason or "customer")
            continue
        customers.append(row)
        stats.accepted += 1
    customers = _dedupe(customers, ("customer_id",))

    products: list[dict[str, Any]] = []
    for raw in _read_csv(source / "products.csv"):
        row, reason = clean_product(raw)
        if row is None:
            stats.bump(reason or "product")
            continue
        products.append(row)
        stats.accepted += 1
    products = _dedupe(products, ("product_id",))
    product_index = {row["product_id"]: row for row in products}
    customer_ids = {row["customer_id"] for row in customers}

    orders: list[dict[str, Any]] = []
    for raw in _read_csv(source / "orders.csv"):
        row, reason = clean_order(raw, customers=customer_ids, products=product_index)
        if row is None:
            stats.bump(reason or "order")
            continue
        orders.append(row)
        stats.accepted += 1
    orders = _dedupe(orders, ("order_id", "product_id"))

    daily = rollup_daily_sales(orders)

    silver = cfg.silver_dir / f"dt={cfg.load_date}"
    gold = cfg.gold_dir / f"dt={cfg.load_date}"
    _write_csv(
        silver / "customers.csv",
        customers,
        ("customer_id", "full_name", "email", "city", "country", "signup_date"),
    )
    _write_csv(
        silver / "products.csv",
        products,
        ("product_id", "sku", "product_name", "category", "unit_price", "active"),
    )
    _write_csv(
        silver / "orders.csv",
        orders,
        (
            "order_id",
            "order_date",
            "customer_id",
            "product_id",
            "qty",
            "unit_price",
            "discount",
            "line_amount",
            "channel",
            "sku",
            "category",
        ),
    )
    _write_csv(
        gold / "dim_customer.csv",
        customers,
        ("customer_id", "full_name", "email", "city", "country", "signup_date"),
    )
    _write_csv(
        gold / "dim_product.csv",
        products,
        ("product_id", "sku", "product_name", "category", "unit_price", "active"),
    )
    _write_csv(
        gold / "fact_orders.csv",
        orders,
        (
            "order_id",
            "order_date",
            "customer_id",
            "product_id",
            "qty",
            "unit_price",
            "discount",
            "line_amount",
            "channel",
            "sku",
            "category",
        ),
    )
    _write_csv(
        gold / "daily_sales.csv",
        daily,
        ("order_date", "category", "order_count", "units", "revenue"),
    )
    return TransformResult(
        stats=stats,
        customers=customers,
        products=products,
        orders=orders,
        daily_sales=daily,
        silver_dir=silver,
        gold_dir=gold,
    )
