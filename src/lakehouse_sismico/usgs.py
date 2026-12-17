from __future__ import annotations

import time
from typing import Any, Callable

import requests

from .config import PipelineConfig


class USGSClient:
    def __init__(self, config: PipelineConfig, session: requests.Session | None = None,
                 sleeper: Callable[[float], None] = time.sleep) -> None:
        self.config = config
        self.session = session or requests.Session()
        self.sleeper = sleeper

    def request(self, endpoint: str, params: dict[str, Any]) -> requests.Response:
        last: requests.Response | None = None
        for attempt in range(self.config.retries):
            response = self.session.get(
                f"{self.config.api_base}/{endpoint}",
                params=params,
                timeout=self.config.request_timeout,
            )
            last = response
            if response.status_code == 429 or response.status_code >= 500:
                if attempt == self.config.retries - 1:
                    break
                self.sleeper(self.config.retry_base_seconds * (2**attempt))
                continue
            response.raise_for_status()
            return response
        assert last is not None
        last.raise_for_status()
        raise RuntimeError("unreachable")

    def count(self, params: dict[str, Any]) -> dict[str, int]:
        payload = self.request("count", params).json()
        return {"count": int(payload["count"]), "maxAllowed": int(payload["maxAllowed"])}

    def query(self, params: dict[str, Any]) -> tuple[bytes, dict[str, Any]]:
        response = self.request("query", params)
        payload = response.json()
        if payload.get("type") != "FeatureCollection":
            raise ValueError("USGS response is not a GeoJSON FeatureCollection")
        return response.content, payload
