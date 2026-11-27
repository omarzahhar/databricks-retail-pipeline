# Databricks notebook source
dbutils.widgets.text("city", "Rabat")

# COMMAND ----------

city = dbutils.widgets.get("city")
print(city)

# COMMAND ----------

orders_df = spark.table("workspace.retail.customers_orders")

# COMMAND ----------

city_orders_df = orders_df.filter(orders_df["state"] == city)
display(city_orders_df)

# COMMAND ----------

from pyspark.sql import functions as F

city_total_df = city_orders_df.groupBy("state").agg(
    F.sum("amount").alias("montant_total")
)

display(city_total_df)

# COMMAND ----------

(
    city_total_df.write
    .format("delta")
    .mode("overwrite")
    .option("replaceWhere", f"state = '{city}'")
    .saveAsTable("workspace.retail.orders_by_city")
)

# COMMAND ----------

display(spark.table("workspace.retail.orders_by_city"))

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT *
# MAGIC FROM workspace.retail.orders_by_city
# MAGIC ORDER BY montant_total DESC;
