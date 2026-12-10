from __future__ import annotations

import json
from pathlib import Path


def _load(project_root: Path, *parts: str) -> dict:
    return json.loads((project_root.joinpath(*parts)).read_text(encoding="utf-8"))


def test_arm_factory_uses_shir_and_git_placeholders(project_root: Path) -> None:
    arm = _load(project_root, "adf", "arm", "azuredeploy.json")
    resources = {item["type"]: item for item in arm["resources"]}
    factory = resources["Microsoft.DataFactory/factories"]
    repo = factory["properties"]["repoConfiguration"]
    assert repo["type"] == "FactoryGitHubConfiguration"
    assert "parameters('gitAccount')" in json.dumps(repo)
    assert "clientSecret" not in json.dumps(arm).lower()
    assert "AccountKey=" not in json.dumps(arm)


def test_factory_git_layout_has_shir_copy_and_kv(project_root: Path) -> None:
    pipeline = _load(project_root, "adf", "factory", "pipeline", "pl_onprem_to_bronze.json")
    names = [act["name"] for act in pipeline["properties"]["activities"]]
    assert "CopyOnPremCsvToBronze" in names
    ir = _load(project_root, "adf", "factory", "integrationRuntime", "ir_selfhosted.json")
    assert ir["properties"]["type"] == "SelfHosted"
    kv = _load(project_root, "adf", "factory", "linkedService", "ls_key_vault.json")
    assert kv["properties"]["type"] == "AzureKeyVault"
    onprem = _load(project_root, "adf", "factory", "linkedService", "ls_onprem_file.json")
    assert onprem["properties"]["connectVia"]["referenceName"] == "ir_selfhosted"
    params = _load(project_root, "adf", "arm", "azuredeploy.parameters.json")
    for value in params["parameters"].values():
        if isinstance(value, dict) and "value" in value:
            assert value["value"] in {"", "main", "/adf/factory", "eastus", "ops@example.com"} or not str(
                value["value"]
            ).startswith("sk-")
