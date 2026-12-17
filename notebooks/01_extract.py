# Databricks notebook source
# MAGIC %md
# MAGIC # 01_extract · da API USGS para a landing
# MAGIC
# MAGIC Extrai 2025 em fatias mensais, valida `/count` contra `features` e grava a resposta byte a byte.

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE CATALOG IF NOT EXISTS sismos;
# MAGIC CREATE SCHEMA IF NOT EXISTS sismos.bronze;
# MAGIC CREATE VOLUME IF NOT EXISTS sismos.bronze.landing;

# COMMAND ----------

import os
import time
import requests


dbutils.widgets.text("ano", "2025")
ANO = int(dbutils.widgets.get("ano"))
API = "https://earthquake.usgs.gov/fdsnws/event/1"
LANDING = "/Volumes/sismos/bronze/landing/terremotos"
FILTRO = {"format": "geojson", "minmagnitude": 2.5, "orderby": "time-asc"}


def chamar(endpoint, params, tentativas=5):
    for tentativa in range(tentativas):
        response = requests.get(f"{API}/{endpoint}", params=params, timeout=60)
        if response.status_code == 429 or response.status_code >= 500:
            if tentativa == tentativas - 1:
                break
            espera = 2**tentativa
            print(f"{response.status_code} em /{endpoint}; nova tentativa em {espera}s")
            time.sleep(espera)
            continue
        response.raise_for_status()
        return response
    response.raise_for_status()


def janela_do_mes(ano, mes):
    inicio = f"{ano}-{mes:02d}-01"
    fim = f"{ano + 1}-01-01" if mes == 12 else f"{ano}-{mes + 1:02d}-01"
    return {**FILTRO, "starttime": inicio, "endtime": fim}


def extrair_mes(ano, mes):
    janela = janela_do_mes(ano, mes)
    contagem = chamar("count", janela).json()
    if contagem["count"] > contagem["maxAllowed"]:
        raise ValueError(f"{contagem['count']} eventos excedem {contagem['maxAllowed']}")
    resposta = chamar("query", janela)
    payload = resposta.json()
    recebidos = len(payload["features"])
    if recebidos != contagem["count"]:
        raise ValueError(f"/count={contagem['count']}, recebidos={recebidos}")
    destino = f"{LANDING}/ano={ano}/mes={mes:02d}.geojson"
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    temporario = destino + ".part"
    with open(temporario, "wb") as stream:
        stream.write(resposta.content)
    os.replace(temporario, destino)
    return contagem["count"], recebidos

# COMMAND ----------

falhas, total = [], 0
print("          /count  recebidos")
for mes in range(1, 13):
    try:
        esperado, recebidos = extrair_mes(ANO, mes)
        total += recebidos
        print(f"✓ {ANO}-{mes:02d} {esperado:>7,} {recebidos:>10,}".replace(",", "."))
    except Exception as erro:  # noqa: BLE001
        falhas.append((mes, str(erro)))
        print(f"✗ {ANO}-{mes:02d} {erro}")
    time.sleep(1)

print(f"total {total:,} eventos".replace(",", "."))
if falhas:
    raise RuntimeError(f"Meses com falha: {falhas}")

# COMMAND ----------

arquivos = dbutils.fs.ls(f"{LANDING}/ano={ANO}/")
print(f"{len(arquivos)} arquivos · {sum(item.size for item in arquivos) / 1e6:.1f} MB")
for item in arquivos:
    print(f"{item.name:<16} {item.size / 1e6:>5.1f} MB")
