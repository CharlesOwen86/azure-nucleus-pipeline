"""Power BI measure definitions. Import gold CSVs; this file is the model stub."""

from __future__ import annotations

from typing import Any

MEASURES: dict[str, str] = {
    "Total Revenue": "SUM ( fact_orders[line_amount] )",
    "Order Lines": "COUNTROWS ( fact_orders )",
    "Units Sold": "SUM ( fact_orders[qty] )",
    "Average Order Value": "DIVIDE ( [Total Revenue], DISTINCTCOUNT ( fact_orders[order_id] ) )",
    "Active Products": "CALCULATE ( COUNTROWS ( dim_product ), dim_product[active] = TRUE () )",
}


def measure_catalog() -> list[dict[str, Any]]:
    return [{"name": name, "dax": dax, "folder": "Harborline"} for name, dax in MEASURES.items()]
