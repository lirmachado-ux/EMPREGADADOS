# Lakehouse Sísmico

Projeto de engenharia de dados baseado na aula 2 da trilha Lakehouse Sísmico. O pipeline coleta eventos sísmicos da API FDSN do USGS, preserva a resposta original em uma landing e carrega uma tabela Bronze Delta com Auto Loader.

## Arquitetura

```text
USGS /count + /query
        |
        v
landing/terremotos/ano=2025/mes=MM.geojson
        |
        v
Auto Loader + checkpoint
        |
        v
sismos.bronze.terremotos_raw
```

A Bronze mantém uma linha por resposta mensal da API, com `features` intacto, sem explodir ou converter os eventos. As únicas colunas adicionadas são `_ingested_at`, `_source_file` e a partição `ano`.

## Estrutura

```text
src/lakehouse_sismico/  lógica Python reutilizável
notebooks/               notebooks importáveis no Databricks
sql/                     bootstrap e validações
scripts/                 comandos locais
config/                  configuração de exemplo
tests/                   testes sem rede
artifacts/               saídas locais, ignoradas pelo Git
data/                    landing local, ignorada pelo Git
docs/                    operação e troubleshooting
```

## Instalação local

```bash
python -m venv .venv
source .venv/bin/activate       # Windows PowerShell: .venv\\Scripts\\Activate.ps1
pip install -e '.[dev]'
pytest -q
```

## Pipeline local

```bash
python scripts/run_extract.py --year 2025
python scripts/run_bronze_local.py
python scripts/run_bronze_local.py
```

Na segunda execução local o resultado esperado é `linhas novas nesta execução: 0`, demonstrando a mesma garantia de idempotência do checkpoint do Auto Loader.

## Databricks

Execute `sql/bootstrap.sql`, depois importe e execute, nesta ordem:

1. `notebooks/01_extract.py`
2. `notebooks/02_bronze.py`
3. `sql/bronze_validations.sql`

No Databricks, a tabela é `sismos.bronze.terremotos_raw`, a landing é `/Volumes/sismos/bronze/landing/terremotos/` e o checkpoint é `/Volumes/sismos/bronze/checkpoints/terremotos_raw`.

Se o workspace usa o catálogo `workspace` em vez de `sismos`, substitua `sismos.` por `workspace.` e ajuste os caminhos `/Volumes/`.

## Critérios de aceite

- 12 arquivos mensais na landing.
- `/count` igual à quantidade de `features` em cada arquivo.
- 12 linhas na Bronze na primeira execução.
- 0 linhas novas na segunda execução.
- `features` preservado como array de structs.
- `_source_file` disponível para auditoria.
- Testes locais passando com `pytest -q`.

## Fonte

USGS Earthquake Hazards Program, API FDSN de eventos: <https://earthquake.usgs.gov/fdsnws/event/1/>. Os dados são disponibilizados pelo USGS para uso público; consulte os termos da fonte antes de distribuir uma cópia do dataset.
