from __future__ import annotations

from nucleus.ingest import bronze_partition, ingest_onprem


def test_ingest_copies_three_csvs(settings) -> None:
    result = ingest_onprem(settings)
    assert result.copied == ("customers.csv", "products.csv", "orders.csv")
    dest = bronze_partition(settings)
    for name in result.copied:
        assert (dest / name).is_file()
        assert (dest / name).read_bytes() == (settings.onprem_dir / name).read_bytes()
