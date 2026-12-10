USE harborline;
GO

CREATE OR ALTER VIEW dbo.v_fact_orders AS
SELECT *
FROM OPENROWSET(
    BULK 'dt=*/fact_orders.csv',
    DATA_SOURCE = 'gold_adls',
    FORMAT = 'CSV',
    PARSER_VERSION = '2.0',
    HEADER_ROW = TRUE
) AS rows;
GO

CREATE OR ALTER VIEW dbo.v_dim_customer AS
SELECT *
FROM OPENROWSET(
    BULK 'dt=*/dim_customer.csv',
    DATA_SOURCE = 'gold_adls',
    FORMAT = 'CSV',
    PARSER_VERSION = '2.0',
    HEADER_ROW = TRUE
) AS rows;
GO

CREATE OR ALTER VIEW dbo.v_dim_product AS
SELECT *
FROM OPENROWSET(
    BULK 'dt=*/dim_product.csv',
    DATA_SOURCE = 'gold_adls',
    FORMAT = 'CSV',
    PARSER_VERSION = '2.0',
    HEADER_ROW = TRUE
) AS rows;
GO

CREATE OR ALTER VIEW dbo.v_daily_sales AS
SELECT *
FROM OPENROWSET(
    BULK 'dt=*/daily_sales.csv',
    DATA_SOURCE = 'gold_adls',
    FORMAT = 'CSV',
    PARSER_VERSION = '2.0',
    HEADER_ROW = TRUE
) AS rows;
GO
