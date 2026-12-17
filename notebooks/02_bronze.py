# Databricks notebook source
# MAGIC %md
# MAGIC # 02_bronze · da landing para a Bronze
# MAGIC
# MAGIC Uma linha por resposta GeoJSON mensal. O Auto Loader registra os caminhos lidos no checkpoint.

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE CATALOG IF NOT EXISTS sismos;
# MAGIC CREATE SCHEMA IF NOT EXISTS sismos.bronze;
# MAGIC CREATE VOLUME IF NOT EXISTS sismos.bronze.landing;
# MAGIC CREATE VOLUME IF NOT EXISTS sismos.bronze.checkpoints;

# COMMAND ----------

from pyspark.sql import functions as F

LANDING = "/Volumes/sismos/bronze/landing/terremotos/"
CKPT = "/Volumes/sismos/bronze/checkpoints/terremotos_raw"
TABELA = "sismos.bronze.terremotos_raw"

antes = spark.table(TABELA).count() if spark.catalog.tableExists(TABELA) else 0

consulta = (
    spark.readStream.format("cloudFiles")
    .option("cloudFiles.format", "json")
    .option("multiLine", "true")
    .option("cloudFiles.inferColumnTypes", "true")
    .option("cloudFiles.schemaLocation", f"{CKPT}/_schema")
    .option("cloudFiles.partitionColumns", "ano")
    .option("cloudFiles.allowOverwrites", "false")
    .load(LANDING)
    .withColumn("_ingested_at", F.current_timestamp())
    .withColumn("_source_file", F.col("_metadata.file_path"))
    .writeStream.option("checkpointLocation", CKPT)
    .trigger(availableNow=True)
    .toTable(TABELA)
)
consulta.awaitTermination()

# COMMAND ----------

placar = (
    spark.table(TABELA)
    .agg(F.count("*").alias("linhas"), F.sum(F.size("features")).alias("eventos"))
    .first()
)
print(f"nesta execução: {placar.linhas - antes} linhas")
print(f"total na tabela: {placar.linhas} linhas")
print(f"eventos: {placar.eventos:,}".replace(",", "."))

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT regexp_extract(_source_file, 'mes=([0-9]+)', 1) AS mes,
# MAGIC        metadata.count AS diz_a_api,
# MAGIC        size(features) AS na_bronze,
# MAGIC        metadata.count = size(features) AS bate
# MAGIC FROM sismos.bronze.terremotos_raw
# MAGIC ORDER BY mes;

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT f.properties.type AS tipo, count(*) AS eventos
# MAGIC FROM (SELECT explode(features) AS f FROM sismos.bronze.terremotos_raw)
# MAGIC GROUP BY ALL ORDER BY eventos DESC;

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT f.id, f.properties.place AS lugar, f.properties.mag AS magnitude,
# MAGIC        timestamp_millis(f.properties.time) AS horario_utc, f.properties.status
# MAGIC FROM (SELECT explode(features) AS f FROM sismos.bronze.terremotos_raw)
# MAGIC ORDER BY magnitude DESC LIMIT 5;

# COMMAND ----------

# MAGIC %sql
# MAGIC DESCRIBE HISTORY sismos.bronze.terremotos_raw;

# COMMAND ----------

# MAGIC %md
# MAGIC ## Recomeçar do zero, apenas em emergência
# MAGIC
# MAGIC Apague tabela e checkpoint juntos; nunca somente um deles.
# MAGIC
# MAGIC ```python
# MAGIC spark.sql("DROP TABLE IF EXISTS sismos.bronze.terremotos_raw")
# MAGIC dbutils.fs.rm("/Volumes/sismos/bronze/checkpoints/terremotos_raw", recurse=True)
# MAGIC ```
