from __future__ import annotations

from nucleus.local_run import run


def test_local_run_writes_gold_and_skips_alert(settings) -> None:
    result = run(settings)
    assert result.copied == ("customers.csv", "products.csv", "orders.csv")
    assert result.alert is None
    assert result.rejected >= 3
    assert result.pbi["revenue_by_category"]
    assert (settings.gold_dir / f"dt={settings.load_date}" / "fact_orders.csv").is_file()
