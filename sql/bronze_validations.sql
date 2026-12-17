-- Conferência por arquivo: a API e o array features precisam bater.
SELECT
  regexp_extract(_source_file, 'mes=([0-9]+)', 1) AS mes,
  metadata.count AS diz_a_api,
  size(features) AS na_bronze,
  metadata.count = size(features) AS bate
FROM sismos.bronze.terremotos_raw
ORDER BY mes;

-- Histórico Delta e linhas gravadas por operação.
SELECT
  version,
  timestamp,
  operation,
  operationMetrics['numOutputRows'] AS linhas_gravadas
FROM (DESCRIBE HISTORY sismos.bronze.terremotos_raw);

-- Tipos de evento dentro da resposta GeoJSON.
SELECT
  f.properties.type AS tipo,
  count(*) AS eventos
FROM (SELECT explode(features) AS f FROM sismos.bronze.terremotos_raw)
GROUP BY ALL
ORDER BY eventos DESC;

-- Cinco maiores eventos do período.
SELECT
  f.id,
  f.properties.place AS lugar,
  f.properties.mag AS magnitude,
  timestamp_millis(f.properties.time) AS horario_utc,
  f.properties.status
FROM (SELECT explode(features) AS f FROM sismos.bronze.terremotos_raw)
ORDER BY magnitude DESC
LIMIT 5;

-- Estrutura da tabela.
DESCRIBE sismos.bronze.terremotos_raw;
