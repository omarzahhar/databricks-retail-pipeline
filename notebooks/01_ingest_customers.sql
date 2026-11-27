-- Databricks notebook source
CREATE OR REPLACE TABLE workspace.retail.customers as select * from read_files('/Volumes/workspace/retail/raw_files/customers.csv' ,  format => 'csv',
  header => true )



-- COMMAND ----------

select * from workspace.retail.customers
