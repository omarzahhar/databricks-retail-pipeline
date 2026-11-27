# Databricks notebook source

sf= spark.read.csv("/Volumes/workspace/retail/raw_files/orders.csv", header = True , inferSchema=True ) 
display(sf)

# COMMAND ----------

sf.printSchema()

# COMMAND ----------

sf = sf.withColumn("amount", sf["amount"].cast("decimal(10,2)"))

# COMMAND ----------

sf.printSchema()

# COMMAND ----------

sf.write.format("Delta").mode("overwrite").saveAsTable("workspace.retail.orders")

# COMMAND ----------

# MAGIC %sql
# MAGIC select * from workspace.retail.orders
