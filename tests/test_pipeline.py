from __future__ import annotations

import json
from pathlib import Path

from lakehouse_sismico.config import PipelineConfig
from lakehouse_sismico.extract import extract_month
from lakehouse_sismico.local_bronze import ingest_once


class FakeClient:
    def count(self, params):
        return {"count": 2, "maxAllowed": 20_000}

    def query(self, params):
        payload = {
            "type": "FeatureCollection",
            "metadata": {"count": 2},
            "features": [{"id": "a"}, {"id": "b"}],
        }
        return json.dumps(payload).encode(), payload


def test_month_window_is_exclusive_and_deterministic():
    config = PipelineConfig(year=2025)
    assert config.month_window(7)["starttime"] == "2025-07-01"
    assert config.month_window(7)["endtime"] == "2025-08-01"
    assert config.month_window(12)["endtime"] == "2026-01-01"


def test_extract_validates_count_before_writing(tmp_path: Path):
    config = PipelineConfig(year=2025, landing_root=tmp_path / "landing")
    result = extract_month(config, FakeClient(), 7)
    assert result.received == result.expected == 2
    assert result.path.read_bytes().startswith(b"{\"type\": \"FeatureCollection\"")


def test_local_bronze_reads_each_file_only_once(tmp_path: Path):
    landing = tmp_path / "landing" / "terremotos" / "ano=2025"
    landing.mkdir(parents=True)
    payload = {"type": "FeatureCollection", "features": []}
    (landing / "mes=01.geojson").write_text(json.dumps(payload), encoding="utf-8")
    bronze = tmp_path / "bronze.jsonl"
    checkpoint = tmp_path / "checkpoint.json"
    assert ingest_once(tmp_path / "landing" / "terremotos", bronze, checkpoint) == 1
    assert ingest_once(tmp_path / "landing" / "terremotos", bronze, checkpoint) == 0
    assert len(bronze.read_text(encoding="utf-8").splitlines()) == 1
