# Azure Nucleus pipeline — Harborline

End-to-end Azure data engineering project that follows [Build a Complete Azure Data Pipeline | Data Factory, Databricks, Synapse, Power BI](https://www.youtube.com/watch?v=-GiuYqoBP9Q&list=PLK--oZI5_S7dzXa7cfFBbVx1Lo5jbAmwT) (Nucleus – Data Engineering, playlist `PLK--oZI5_S7dzXa7cfFBbVx1Lo5jbAmwT`). Part 1 is `-GiuYqoBP9Q`. The long companion cut is [VbylwrrfTj4](https://www.youtube.com/watch?v=VbylwrrfTj4) (2:38:46).

This repository is **original code**, not a transcript dump. Sample CSVs are a made-up Harborline outfitter extract. Sibling of the CodeWithYu AWS folders under `C:\Users\thoma\OneDrive\Documents\data-projects` — do not mix the trees.

Local path: **no Azure apply**. Terraform flags (`enable_resource_group`, `enable_storage`, `enable_data_factory`, `enable_key_vault`, `enable_databricks`, `enable_synapse`, `enable_logic_app`, `enable_monitor`) default **false**. GitHub Actions runs **ruff, pytest, a secret scan, and `terraform fmt` + `validate`**. It never runs `plan` or `apply`.

## Architecture

```mermaid
flowchart LR
  subgraph OnPrem["On-prem file share"]
    CSV[Harborline CSVs]
  end

  subgraph ADF["Azure Data Factory"]
    Git[Git collaboration]
    SHIR[Self-Hosted IR]
    Pipe[pl_onprem_to_bronze]
  end

  subgraph Lake["ADLS Gen2"]
    Bronze[bronze]
    Silver[silver]
    Gold[gold]
  end

  subgraph Reliability["Reliability"]
    Logic[Logic Apps email]
    Monitor[Azure Monitor]
  end

  subgraph Transform["Databricks"]
    Scope[Key Vault secret scope]
    Clean[clean notebooks]
  end

  subgraph Serve["Serve"]
    Synapse[Synapse SQL]
    PBI[Power BI]
  end

  CSV --> SHIR --> Pipe
  Git --- Pipe
  Pipe --> Bronze
  Pipe -.->|failed run| Monitor --> Logic
  Bronze --> Clean
  Scope --> Clean
  Clean --> Silver --> Gold
  Gold --> Synapse --> PBI
```

Lake prefixes (local mock under `data/lake/`, Terraform when `enable_storage=true`): `bronze/onprem/dt=…`, `silver/dt=…`, `gold/dt=…`.

## How to run locally without Azure

Unit tests and the file-lake demo need only Python 3.11 (3.10 works on this machine). **No Azure account, no SHIR, no keys.**

```powershell
cd C:\Users\thoma\OneDrive\Documents\data-projects\azure-nucleus-pipeline
python -m venv .venv
.\.venv\Scripts\activate
python -m pip install -r requirements-dev.txt
copy .env.example .env
python -m pytest
python -m nucleus scan
python -m nucleus run
```

That copies `data/onprem/*.csv` into bronze, drops dirty customer/order rows, writes silver + gold, and prints Synapse-shaped aggregates for Power BI.

Terraform on a machine that has the CLI (CI installs it):

```powershell
cd terraform
terraform init -backend=false
terraform fmt -check -recursive
terraform validate
# terraform plan   # only if you accept a real Azure plan and have flipped flags
```

**Do not apply from this repo's default path.**

## Video coverage

Playlist parts map to the long-video chapters (fetched 2026-12-09). Full table: parent `SERIES.md`.

| Part | Id | Topic | In this repo |
| --- | --- | --- | --- |
| 1 | `-GiuYqoBP9Q` | Intro | README |
| 2 | `1bqWRw1mjy4` | Architecture | mermaid |
| 3 | `qdiI5ZgEpmQ` | Dataset | `data/onprem/` |
| 4 | `WNDkV2-_rb4` | Resource group + storage | `terraform/storage.tf` |
| 5 | `wDKrr7jGQI4` | Data Factory | `adf/` + `terraform/adf.tf` |
| 6 | `3V4ZoXIpeaw` | ADF Git | ARM `repoConfiguration`, factory JSON |
| 7 | `qRIN31aWL5M` | Self-Hosted IR | `ir_selfhosted.json` |
| 8 | `zXCFye1r6PQ` | Linked services | `adf/factory/linkedService/` |
| 9 | `QgIBjFEXrN8` | Copy pipeline | `pl_onprem_to_bronze.json` |
| 10–11 | `OZ6IgT10Pwc` / `GmGG52GMUpE` | Logic App | `logic-apps/adf-failure-email.json` |
| 12 | `HRy7qxwHxCI` | Azure Monitor | `terraform/monitor.tf` |
| 13–14 | `Sxcgh4x1suw` / `8gWAirqbnLI` | Trigger + recap | `tr_daily_ingest.json` |
| 15 | `oUDBcNqS1IM` | Databricks workspace | `terraform/databricks.tf` |
| 16–17 | `Wv-vnThiCIE` / `oonqiyQd4RI` | Key Vault + secret scope | `terraform/keyvault.tf`, `databricks/secret-scope.md` |
| 18 | `yPBLk2B3UXI` | Cleaning | `nucleus/transform.py`, notebooks |
| 19–21 | `NiRK4fdfMAk` … `sPlNMfV0hH0` | Synapse | `synapse/sql/`, `nucleus/synapse.py` |
| 22 | `v5Y_SJQkUhw` | Power BI | `powerbi/` |
| Full | `VbylwrrfTj4` | 2h38 companion | same tree |

## Layout

| Path | Role |
| --- | --- |
| `data/onprem/` | Sample CSVs the SHIR would read |
| `adf/arm/` | ARM template for factory + SHIR + linked services |
| `adf/factory/` | ADF Git collaboration folder |
| `logic-apps/` | Failure-email workflow stub |
| `databricks/notebooks/` | Bronze check, silver clean, gold star |
| `synapse/sql/` | Serverless views + Power BI SQL |
| `terraform/` | Optional Azure resources, flags default off |
| `nucleus/` | Local ingest / transform / scan / run |
| `tests/` | Pytest, no Azure |

## License

MIT. See `LICENSE`.
