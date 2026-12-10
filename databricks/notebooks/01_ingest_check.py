# Databricks notebook source
# MAGIC %md
# MAGIC # Bronze ingest check
# MAGIC Reads Harborline CSVs that ADF + SHIR landed in ADLS bronze.
# MAGIC Storage keys come from Databricks secret scope `nucleus-kv` (backed by Key Vault).
# MAGIC The Spark-free twin of these checks is `nucleus.ingest` / `nucleus.transform.clean_customer`.

# COMMAND ----------

scope = "nucleus-kv"
secret_name = "adls-access-key"
storage_key = dbutils.secrets.get(scope=scope, key=secret_name)
spark.conf.set(
    "fs.azure.account.key.stnucleuslake.dfs.core.windows.net",
    storage_key,
)

bronze = "abfss://bronze@stnucleuslake.dfs.core.windows.net/onprem/"
for name in ("customers", "products", "orders"):
    df = spark.read.option("header", True).csv(f"{bronze}*/{name}.csv")
    assert df.count() > 0, f"bronze {name} is empty"
    display(df.limit(5))
