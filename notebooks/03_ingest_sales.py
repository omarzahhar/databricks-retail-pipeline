# Databricks notebook source
kf = spark.read.csv("/Volumes/workspace/retail/raw_files/sales.csv", header = True , inferSchema = True )
display(kf)

# COMMAND ----------

kf.printSchema()

# COMMAND ----------

kf = kf.withColumn("sale_amount", kf["sale_amount"].cast("decimal(10,2)")) 

# COMMAND ----------

kf.printSchema()


# COMMAND ----------

display(kf)

# COMMAND ----------

kf.write.format("delta").mode("overwrite").saveAsTable("workspace.retail.sales")


# COMMAND ----------

# MAGIC %sql
# MAGIC select * from workspace.retail.sales
