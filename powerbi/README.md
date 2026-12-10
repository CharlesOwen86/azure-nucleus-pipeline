# Power BI (local gold, then Synapse)

No `.pbix` is committed (binary). After `python -m nucleus run`:

1. Get Data → Text/CSV → `data/lake/gold/dt=2026-03-06/*.csv`
2. Relationships: `fact_orders.customer_id` → `dim_customer.customer_id`, `fact_orders.product_id` → `dim_product.product_id`
3. Paste measures from `measures.dax`
4. On Azure, switch the source to Synapse serverless views in `synapse/sql/02_gold_views.sql`

Starter visuals: revenue by category, revenue by country, units by channel, daily revenue trend.
