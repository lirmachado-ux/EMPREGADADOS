# Operação

## Execução local

A execução local serve para validar a lógica sem um cluster Databricks. Ela grava GeoJSON em `data/landing` e simula o checkpoint do Auto Loader em `artifacts/checkpoints`.

```bash
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\\Scripts\\activate
pip install -e '.[dev]'
pytest -q
python scripts/run_extract.py --year 2025
python scripts/run_bronze_local.py
python scripts/run_bronze_local.py  # esperado: 0 linhas novas
```

A extração consulta 24 vezes a API: uma chamada `/count` e uma `/query` por mês. A API é pública, mas o script mantém uma pausa implícita apenas entre tentativas; para uso em produção, acrescente um intervalo entre meses conforme a política do provedor.

## Execução no Databricks

1. Execute `sql/bootstrap.sql` no SQL Editor.
2. Importe `notebooks/01_extract.py` para `Workspace/lakehouse-sismico`.
3. Execute o notebook com o widget `ano=2025`.
4. Importe `notebooks/02_bronze.py`.
5. Execute a primeira carga e depois a célula do Auto Loader novamente.
6. Execute `sql/bronze_validations.sql`.

A primeira execução deve transformar 12 arquivos em 12 linhas na Bronze. A segunda deve gravar zero linhas novas, pois o checkpoint já registrou todos os caminhos.

## Reprocessamento controlado

Para recomeçar do zero, apague a tabela e o checkpoint juntos. Nunca remova somente um deles: apagar apenas a tabela impede a reingestão; apagar apenas o checkpoint duplica os arquivos.

```python
spark.sql("DROP TABLE IF EXISTS sismos.bronze.terremotos_raw")
dbutils.fs.rm("/Volumes/sismos/bronze/checkpoints/terremotos_raw", recurse=True)
```

## Observabilidade

- `/count` diferente de `len(features)`: falha antes da gravação.
- Qualquer mês com erro: o notebook termina vermelho depois de tentar os demais.
- Bronze com linhas novas na segunda execução: investigar o checkpoint.
- `_rescued_data` preenchida: houve mudança de schema ou campo inesperado.
