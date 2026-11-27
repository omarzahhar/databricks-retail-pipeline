# Databricks notebook source
customers_df = spark.table("workspace.retail.customers")
orders_df = spark.table("workspace.retail.orders")


# COMMAND ----------

display(customers_df)
display(orders_df)


# COMMAND ----------



# COMMAND ----------

customers_orders_df = orders_df.join(customers_df, on =("customer_id"), how = "left")
display(customers_orders_df)

# COMMAND ----------

customers_orders_df.write.format("delta").mode("overwrite").saveAsTable("workspace.retail.customers_orders")



# COMMAND ----------

# MAGIC %sql
# MAGIC select * from workspace.retail.customers_orders

# COMMAND ----------

# MAGIC %sql
# MAGIC select distinct state from workspace.retail.customers_orders

# COMMAND ----------

city_rows = spark.sql("""SELECT DISTINCT state
FROM workspace.retail.customers_orders;""").collect()

# COMMAND ----------

print(city_rows)

# COMMAND ----------

cities = []
for i in city_rows:
    cities.append(i["state"])

# COMMAND ----------

print(cities)

# COMMAND ----------

dbutils.jobs.taskValues.set(key= "cities", value= cities)

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE OR REPLACE TABLE workspace.retail.orders_by_city
# MAGIC USING DELTA
# MAGIC AS
# MAGIC SELECT state, SUM(amount) AS montant_total
# MAGIC FROM workspace.retail.customers_orders
# MAGIC WHERE 1 = 0
# MAGIC GROUP BY state;
