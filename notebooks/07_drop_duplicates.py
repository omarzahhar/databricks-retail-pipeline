# Databricks notebook source
sales_df = spark.table("workspace.retail.customers_sales")

# COMMAND ----------

sales_clean_df = sales_df.dropDuplicates(["sale_id"])

# COMMAND ----------

display(sales_clean_df)

# COMMAND ----------

sales_clean_df.write.mode("overwrite").saveAsTable("workspace.retail.customers_sales_clean")
