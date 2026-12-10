from __future__ import annotations

import re
from pathlib import Path

FLAGS = (
    "enable_resource_group",
    "enable_storage",
    "enable_data_factory",
    "enable_key_vault",
    "enable_databricks",
    "enable_synapse",
    "enable_logic_app",
    "enable_monitor",
)


def test_expensive_azure_flags_default_off(project_root: Path) -> None:
    variables = (project_root / "terraform" / "variables.tf").read_text(encoding="utf-8")
    example = (project_root / "terraform" / "terraform.tfvars.example").read_text(encoding="utf-8")
    for flag in FLAGS:
        assert flag in variables
        assert re.search(r"default\s*=\s*false", variables)
        assert re.search(rf"^{re.escape(flag)}\s*=\s*false", example, re.M)
    assert "sql_administrator_login_password" in variables
    assert "sensitive   = true" in variables or "sensitive = true" in variables


def test_terraform_never_embeds_secrets(project_root: Path) -> None:
    text = ""
    for path in (project_root / "terraform").glob("*.tf"):
        text += path.read_text(encoding="utf-8")
    assert "AccountKey=" not in text
    assert "client_secret" not in text.lower() or 'variable "sql_administrator_login_password"' in text
    assert "azurerm_key_vault_secret" not in text
    assert "azurerm_storage_account" in text
    assert "azurerm_data_factory" in text
    assert "azurerm_databricks_workspace" in text
    assert "azurerm_synapse_workspace" in text
    assert "azurerm_logic_app_workflow" in text
    assert "azurerm_monitor_metric_alert" in text
