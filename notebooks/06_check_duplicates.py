# Databricks notebook source
sales_check_df = spark.table("workspace.retail.customers_sales")

# COMMAND ----------

display(sales_check_df)

# COMMAND ----------

# MAGIC %sql
# MAGIC select sale_id ,count(*) as  nombre_lignes from workspace.retail.customers_sales group by sale_id 
# MAGIC having count(*) > 1

# COMMAND ----------

duplicates_df = spark.sql("""select sale_id ,count(*) as  nombre_lignes from workspace.retail.customers_sales group by sale_id 
having count(*) > 1""")

# COMMAND ----------

duplicate_count = duplicates_df.count()

# COMMAND ----------

dbutils.jobs.taskValues.set(key= "duplicate_count" , value= duplicate_count )
