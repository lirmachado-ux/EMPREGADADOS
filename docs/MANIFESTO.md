# Manifesto de entregáveis

| Arquivo | Responsabilidade |
|---|---|
| `notebooks/01_extract.py` | API USGS, retry, contagem, extração mensal, landing idempotente |
| `notebooks/02_bronze.py` | Auto Loader, schema, checkpoint, tabela Delta e consultas |
| `src/lakehouse_sismico/config.py` | Configuração e janelas mensais |
| `src/lakehouse_sismico/usgs.py` | Cliente HTTP resiliente |
| `src/lakehouse_sismico/extract.py` | Orquestração e validação da extração |
| `src/lakehouse_sismico/local_bronze.py` | Simulação local do comportamento do checkpoint |
| `sql/bootstrap.sql` | Catálogo, schema e volumes |
| `sql/bronze_validations.sql` | Consultas de conferência |
| `scripts/run_extract.py` | Execução local da extração |
| `scripts/run_bronze_local.py` | Execução local da Bronze |
| `tests/test_pipeline.py` | Testes unitários sem rede |
| `docs/OPERACAO.md` | Procedimentos de execução e reprocessamento |
| `docs/TROUBLESHOOTING.md` | Diagnóstico de falhas |
