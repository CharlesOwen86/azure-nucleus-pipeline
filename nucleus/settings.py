from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class Settings:
    """Paths and thresholds. No cloud credentials live here."""

    root: Path
    onprem_dir: Path
    bronze_dir: Path
    silver_dir: Path
    gold_dir: Path
    load_date: str
    max_reject_rate: float
    secret_scope: str
    storage_secret_name: str
    alert_email: str


def load_settings(root: Path | None = None) -> Settings:
    base = root or ROOT
    load_date = os.environ.get("NUCLEUS_LOAD_DATE", "2026-03-06")
    reject = float(os.environ.get("NUCLEUS_MAX_REJECT_RATE", "0.25"))
    return Settings(
        root=base,
        onprem_dir=base / "data" / "onprem",
        bronze_dir=base / "data" / "lake" / "bronze",
        silver_dir=base / "data" / "lake" / "silver",
        gold_dir=base / "data" / "lake" / "gold",
        load_date=load_date,
        max_reject_rate=reject,
        secret_scope=os.environ.get("NUCLEUS_SECRET_SCOPE", "nucleus-kv"),
        storage_secret_name=os.environ.get("NUCLEUS_STORAGE_SECRET", "adls-access-key"),
        alert_email=os.environ.get("NUCLEUS_ALERT_EMAIL", "ops@example.com"),
    )
