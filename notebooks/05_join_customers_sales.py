# Databricks notebook source
customers_df = spark.table("workspace.retail.customers")
sales_df = spark.table("workspace.retail.sales")

# COMMAND ----------

customers_sales_df = sales_df.join(customers_df, on = "customer_id", how = "left")


# COMMAND ----------

display(customers_sales_df)

# COMMAND ----------

customers_sales_df.write.format("delta").mode("overwrite").saveAsTable("workspace.retail.customers_sales")
