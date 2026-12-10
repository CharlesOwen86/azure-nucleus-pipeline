from __future__ import annotations

from pathlib import Path

import pytest

from nucleus.settings import Settings, load_settings

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def project_root() -> Path:
    return ROOT


@pytest.fixture
def settings(tmp_path: Path, project_root: Path) -> Settings:
    onprem = tmp_path / "onprem"
    onprem.mkdir()
    for name in ("customers.csv", "products.csv", "orders.csv"):
        (onprem / name).write_bytes((project_root / "data" / "onprem" / name).read_bytes())
    return Settings(
        root=tmp_path,
        onprem_dir=onprem,
        bronze_dir=tmp_path / "lake" / "bronze",
        silver_dir=tmp_path / "lake" / "silver",
        gold_dir=tmp_path / "lake" / "gold",
        load_date="2026-03-06",
        max_reject_rate=0.25,
        secret_scope="nucleus-kv",
        storage_secret_name="adls-access-key",
        alert_email="ops@example.com",
    )


@pytest.fixture
def repo_settings(project_root: Path) -> Settings:
    return load_settings(project_root)
