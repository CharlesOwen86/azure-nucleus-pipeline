from __future__ import annotations

from nucleus.ingest import ingest_onprem
from nucleus.pbi import MEASURES, measure_catalog
from nucleus.synapse import PBI_REVENUE_SQL, powerbi_dataset
from nucleus.transform import transform_bronze


def test_gold_aggregates_match_orders(settings) -> None:
    ingest_onprem(settings)
    transformed = transform_bronze(settings)
    dataset = powerbi_dataset(settings)
    categories = {row["category"]: row for row in dataset["revenue_by_category"]}
    expected_camping = sum(row["line_amount"] for row in transformed.orders if row["category"] == "Camping")
    assert float(categories["Camping"]["revenue"]) == expected_camping
    countries = {row["country"] for row in dataset["revenue_by_country"]}
    assert "US" in countries
    assert "GB" in countries
    assert "SELECT" in PBI_REVENUE_SQL


def test_powerbi_measures_are_dax() -> None:
    catalog = measure_catalog()
    assert set(MEASURES) == {item["name"] for item in catalog}
    assert "SUM ( fact_orders[line_amount] )" in MEASURES["Total Revenue"]
    assert "DIVIDE" in MEASURES["Average Order Value"]
