# Databricks notebook source
dbutils.widgets.text("source_table", "workspace.retail.customers_sales_clean")

# COMMAND ----------

# MAGIC %sql
# MAGIC create or replace table workspace.retail.sales_by_city as select state , sum(sale_amount) as montant_total FROM IDENTIFIER(:source_table)
# MAGIC group by state 

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT * FROM workspace.retail.sales_by_city;
