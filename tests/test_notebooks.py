from __future__ import annotations

from pathlib import Path


def test_databricks_notebooks_use_secret_scope_name_only(project_root: Path) -> None:
    notebooks = list((project_root / "databricks" / "notebooks").glob("*.py"))
    assert {path.name for path in notebooks} == {
        "01_ingest_check.py",
        "02_clean_orders.py",
        "03_gold_star.py",
    }
    joined = "\n".join(path.read_text(encoding="utf-8") for path in notebooks)
    assert "dbutils.secrets.get" in joined
    assert "nucleus-kv" in joined
    assert "adls-access-key" in joined
    assert "bronze" in joined
    assert "silver" in joined
    assert "gold" in joined
    assert "AccountKey=" not in joined
    assert "pipeline.clean_customer" in joined or "clean_customer" in joined


def test_ipynb_companion_exists(project_root: Path) -> None:
    notebook = project_root / "databricks" / "notebooks" / "02_clean_orders.ipynb"
    assert notebook.is_file()
    text = notebook.read_text(encoding="utf-8")
    assert "cells" in text
    assert "AccountKey=" not in text
