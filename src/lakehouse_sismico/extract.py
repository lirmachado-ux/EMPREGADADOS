from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from .config import PipelineConfig
from .usgs import USGSClient


@dataclass(frozen=True)
class MonthResult:
    year: int
    month: int
    expected: int
    received: int
    path: Path


def extract_month(config: PipelineConfig, client: USGSClient, month: int) -> MonthResult:
    params = config.month_window(month)
    expected_payload = client.count(params)
    expected = expected_payload["count"]
    maximum = expected_payload["maxAllowed"]
    if expected > maximum:
        raise ValueError(f"{expected} eventos excedem o limite de {maximum}")

    raw_bytes, payload = client.query(params)
    received = len(payload.get("features", []))
    if received != expected:
        raise ValueError(f"/count informou {expected}, mas /query trouxe {received}")

    destination = config.landing_year / f"mes={month:02d}.geojson"
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_suffix(destination.suffix + ".part")
    with temporary.open("wb") as stream:
        stream.write(raw_bytes)
    os.replace(temporary, destination)
    return MonthResult(config.year, month, expected, received, destination)


def extract_year(config: PipelineConfig, client: USGSClient,
                 on_result: Callable[[MonthResult], None] | None = None) -> list[MonthResult]:
    results: list[MonthResult] = []
    failures: list[tuple[int, str]] = []
    for month in range(1, 13):
        try:
            result = extract_month(config, client, month)
            results.append(result)
            if on_result:
                on_result(result)
        except Exception as error:  # noqa: BLE001 - acumulamos todos os meses antes de falhar
            failures.append((month, str(error)))
    if failures:
        formatted = ", ".join(f"{month:02d}: {message}" for month, message in failures)
        raise RuntimeError(f"{len(failures)} mês(es) falharam: {formatted}")
    return results
