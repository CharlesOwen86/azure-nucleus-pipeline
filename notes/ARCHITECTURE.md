# Harborline architecture notes

Playlist: https://www.youtube.com/watch?v=-GiuYqoBP9Q&list=PLK--oZI5_S7dzXa7cfFBbVx1Lo5jbAmwT

On this PC the same boxes are files:

| Azure | Local |
| --- | --- |
| On-prem CSV share + SHIR | `data/onprem/` + `nucleus.ingest` |
| ADF Git | `adf/factory/` |
| ADLS bronze/silver/gold | `data/lake/{bronze,silver,gold}/` |
| Logic Apps + Monitor | `logic-apps/` + `nucleus.alerts` |
| Databricks + Key Vault scope | notebooks + `nucleus.transform` |
| Synapse SQL | `nucleus.synapse` (sqlite) + `synapse/sql/` |
| Power BI | `powerbi/` + gold CSVs |

Secret names only: `nucleus-kv` / `adls-access-key`. Values stay in Key Vault when you deploy.
