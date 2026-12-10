# Databricks notebook source
# MAGIC %md
# MAGIC # Gold star schema for Synapse and Power BI
# MAGIC Writes `dim_customer`, `dim_product`, `fact_orders`, and `daily_sales` into the gold container.

# COMMAND ----------

scope = "nucleus-kv"
spark.conf.set(
    "fs.azure.account.key.stnucleuslake.dfs.core.windows.net",
    dbutils.secrets.get(scope=scope, key="adls-access-key"),
)

silver = "abfss://silver@stnucleuslake.dfs.core.windows.net"
gold = "abfss://gold@stnucleuslake.dfs.core.windows.net"

customers = spark.read.option("header", True).csv(f"{silver}/customers")
products = spark.read.option("header", True).csv(f"{silver}/products")
orders = spark.read.option("header", True).csv(f"{silver}/orders")

daily = (
    orders.groupBy("order_date", "category")
    .agg({"order_id": "count", "qty": "sum", "line_amount": "sum"})
    .withColumnRenamed("count(order_id)", "order_count")
    .withColumnRenamed("sum(qty)", "units")
    .withColumnRenamed("sum(line_amount)", "revenue")
)

customers.write.mode("overwrite").option("header", True).csv(f"{gold}/dim_customer")
products.write.mode("overwrite").option("header", True).csv(f"{gold}/dim_product")
orders.write.mode("overwrite").option("header", True).csv(f"{gold}/fact_orders")
daily.write.mode("overwrite").option("header", True).csv(f"{gold}/daily_sales")
