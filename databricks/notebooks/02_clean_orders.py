# Databricks notebook source
# MAGIC %md
# MAGIC # Clean Harborline orders (silver)
# MAGIC Same rules as `nucleus.transform.clean_customer`, `clean_product`, and `clean_order`:
# MAGIC trim names, map countries, parse mixed dates, drop blank qty / negative qty, drop unknown customers.

# COMMAND ----------

from pyspark.sql import functions as F

scope = "nucleus-kv"
spark.conf.set(
    "fs.azure.account.key.stnucleuslake.dfs.core.windows.net",
    dbutils.secrets.get(scope=scope, key="adls-access-key"),
)

bronze = "abfss://bronze@stnucleuslake.dfs.core.windows.net/onprem"
silver = "abfss://silver@stnucleuslake.dfs.core.windows.net"

country_map = F.create_map(
    F.lit("usa"), F.lit("US"),
    F.lit("us"), F.lit("US"),
    F.lit("united states"), F.lit("US"),
    F.lit("united kingdom"), F.lit("GB"),
    F.lit("uk"), F.lit("GB"),
    F.lit("canada"), F.lit("CA"),
    F.lit("vn"), F.lit("VN"),
    F.lit("ireland"), F.lit("IE"),
)

customers = (
    spark.read.option("header", True).csv(f"{bronze}/*/customers.csv")
    .withColumn("customer_id", F.trim("customer_id"))
    .withColumn("full_name", F.trim("full_name"))
    .withColumn("country", country_map[F.lower(F.trim("country"))])
    .filter(F.col("full_name") != "")
    .filter(F.col("country").isNotNull())
    .dropDuplicates(["customer_id"])
)

products = (
    spark.read.option("header", True).csv(f"{bronze}/*/products.csv")
    .withColumn("unit_price", F.col("unit_price").cast("double"))
    .withColumn("active", F.upper("active").isin("Y", "YES", "TRUE", "1"))
    .dropDuplicates(["product_id"])
)

orders = (
    spark.read.option("header", True).csv(f"{bronze}/*/orders.csv")
    .withColumn("qty", F.col("qty").cast("int"))
    .withColumn("unit_price", F.col("unit_price").cast("double"))
    .withColumn("discount", F.coalesce(F.col("discount").cast("double"), F.lit(0.0)))
    .withColumn(
        "order_date",
        F.coalesce(
            F.to_date("order_date", "yyyy-MM-dd"),
            F.to_date("order_date", "MM/dd/yyyy"),
        ),
    )
    .filter(F.col("qty") > 0)
    .filter(F.col("unit_price") >= 0)
    .filter((F.col("discount") >= 0) & (F.col("discount") < 1))
    .join(customers.select("customer_id"), on="customer_id", how="inner")
    .join(products.select("product_id", "sku", "category"), on="product_id", how="inner")
    .withColumn("line_amount", F.round(F.col("qty") * F.col("unit_price") * (1 - F.col("discount")), 2))
    .dropDuplicates(["order_id", "product_id"])
)

customers.write.mode("overwrite").option("header", True).csv(f"{silver}/customers")
products.write.mode("overwrite").option("header", True).csv(f"{silver}/products")
orders.write.mode("overwrite").option("header", True).csv(f"{silver}/orders")
