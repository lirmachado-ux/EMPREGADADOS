# Troubleshooting

## `NO_SUCH_CATALOG_EXCEPTION`

Execute `sql/bootstrap.sql` ou troque `sismos` por `workspace` se o ambiente utilizar o catálogo padrão.

## Todos os registros aparecem como `_corrupt_record`

A resposta do USGS é um único objeto JSON multilinha. Use `.option("multiLine", "true")` tanto na leitura de teste quanto no Auto Loader.

## Segunda execução grava novamente os 12 arquivos

Verifique se o `checkpointLocation` é fixo, exclusivo da tabela e não foi apagado. Não compartilhe o checkpoint entre tabelas.

## Arquivo reescrito não aparece na Bronze

O Auto Loader identifica arquivos pelo caminho. Reescrever `mes=07.geojson` não é uma carga incremental; para revisões, o desenho futuro deve gerar novos arquivos com nomes novos ou usar uma camada Silver com `MERGE`.

## `/count` e `features` divergem

Não grave o arquivo. Verifique a resposta, o intervalo temporal exclusivo e possíveis alterações da API. O notebook tenta os demais meses e termina com erro para tornar a falha visível.

## Falha 400

Não repita automaticamente. O pedido está inválido ou excede o limite de 20.000 eventos. Divida a janela temporal e valide cada fatia com `/count`.
