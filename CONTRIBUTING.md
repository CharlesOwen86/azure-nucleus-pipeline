# Contributing

Thanks for improving this pipeline. Keep changes small, tested, and free of secrets.

## Setup

```bash
python3.11 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
make install
```

Copy examples, never commit the filled-in files:

```bash
cp .env.example .env
cp terraform/terraform.tfvars.example terraform/terraform.tfvars
```

## Checks to run locally

```bash
make lint
make test
make scan
```

GitHub Actions runs Ruff + Pytest + `python -m nucleus scan` on Python 3.11, plus `terraform fmt` and `terraform validate`. Unit tests must pass without Azure, Databricks, Synapse, or a Self-Hosted IR. `python -m nucleus run` is the no-cloud path.

## Project conventions

- `nucleus/transform.py` is the Spark-free twin of `databricks/notebooks/02_clean_orders.py`.
- Sample extracts live in `data/onprem/`. Extra edge rows stay in `tests/fixtures/`.
- ADF Git layout is `adf/factory/`. ARM is `adf/arm/`.
- Terraform compute flags default **false**. Do not add `azurerm_key_vault_secret` with a value.
- Do not commit `.env`, `terraform.tfvars`, storage keys, or lake dumps.

## Pull requests

1. Branch from `main`.
2. Include tests for ingest, transform, ADF JSON, or Terraform flag changes.
3. Describe whether you touched the local runner, the ADF Git JSON, or Azure Terraform.
