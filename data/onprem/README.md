# On-prem Harborline extracts

Original sample CSVs that stand in for a file share the Self-Hosted Integration Runtime would read.

| File | Grain | Intentional dirt |
| --- | --- | --- |
| `customers.csv` | One row per customer | Leading/trailing spaces, mixed country names, a blank name |
| `products.csv` | One row per SKU | Inactive lantern (`active=N`) |
| `orders.csv` | One line per order × product | Mixed dates, blank qty, negative qty, duplicate `O1002`, order for the blank-name customer |

`python -m nucleus ingest` copies these into `data/lake/bronze/onprem/dt=<load_date>/`.
