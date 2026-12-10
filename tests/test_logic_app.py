from __future__ import annotations

import json
from pathlib import Path


def test_logic_app_stub_emails_on_adf_failure(project_root: Path) -> None:
    stub = json.loads((project_root / "logic-apps" / "adf-failure-email.json").read_text(encoding="utf-8"))
    definition = stub["definition"]
    assert "When_ADF_pipeline_fails" in definition["triggers"]
    assert "Send_failure_email" in definition["actions"]
    blob = json.dumps(stub)
    assert "office365" in blob.lower()
    assert "password" not in blob.lower()
    assert "AccountKey=" not in blob
    assert stub["parameters"]["alertEmail"]["defaultValue"] == "ops@example.com"
