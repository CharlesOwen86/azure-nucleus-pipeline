-- Power BI DirectQuery / Import against Synapse serverless.
-- Local twin: nucleus.synapse.PBI_REVENUE_SQL / PBI_COUNTRY_SQL

SELECT
    p.category,
    COUNT(*) AS order_lines,
    SUM(CAST(f.qty AS INT)) AS units,
    ROUND(SUM(CAST(f.line_amount AS FLOAT)), 2) AS revenue
FROM dbo.v_fact_orders AS f
JOIN dbo.v_dim_product AS p ON p.product_id = f.product_id
GROUP BY p.category
ORDER BY revenue DESC;

SELECT
    c.country,
    COUNT(DISTINCT f.order_id) AS orders,
    ROUND(SUM(CAST(f.line_amount AS FLOAT)), 2) AS revenue
FROM dbo.v_fact_orders AS f
JOIN dbo.v_dim_customer AS c ON c.customer_id = f.customer_id
GROUP BY c.country
ORDER BY revenue DESC;
