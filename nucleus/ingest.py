"""Self-hosted IR stand-in: copy on-prem CSVs into the bronze lake prefix."""

from __future__ import annotations

import shutil
from dataclasses import dataclass
from pathlib import Path

from nucleus.settings import Settings, load_settings

ONPREM_FILES = ("customers.csv", "products.csv", "orders.csv")


@dataclass(frozen=True)
class IngestResult:
    load_date: str
    copied: tuple[str, ...]
    bronze_dir: Path


def bronze_partition(settings: Settings) -> Path:
    return settings.bronze_dir / "onprem" / f"dt={settings.load_date}"


def ingest_onprem(settings: Settings | None = None) -> IngestResult:
    cfg = settings or load_settings()
    missing = [name for name in ONPREM_FILES if not (cfg.onprem_dir / name).is_file()]
    if missing:
        raise FileNotFoundError(f"on-prem CSVs missing: {', '.join(missing)}")
    dest = bronze_partition(cfg)
    dest.mkdir(parents=True, exist_ok=True)
    copied: list[str] = []
    for name in ONPREM_FILES:
        shutil.copy2(cfg.onprem_dir / name, dest / name)
        copied.append(name)
    return IngestResult(load_date=cfg.load_date, copied=tuple(copied), bronze_dir=dest)
