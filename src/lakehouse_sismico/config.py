from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class PipelineConfig:
    """Configuração compartilhada entre extração, simulação local e notebooks."""

    year: int = 2025
    min_magnitude: float = 2.5
    api_base: str = "https://earthquake.usgs.gov/fdsnws/event/1"
    landing_root: Path = Path("data/landing/terremotos")
    local_checkpoint: Path = Path("artifacts/checkpoints/terremotos_raw.json")
    local_bronze: Path = Path("artifacts/bronze/terremotos_raw.jsonl")
    request_timeout: int = 60
    retries: int = 5
    retry_base_seconds: float = 1.0

    @property
    def filters(self) -> dict[str, object]:
        return {
            "format": "geojson",
            "minmagnitude": self.min_magnitude,
            "orderby": "time-asc",
        }

    @property
    def landing_year(self) -> Path:
        return self.landing_root / f"ano={self.year}"

    def month_window(self, month: int) -> dict[str, object]:
        if month not in range(1, 13):
            raise ValueError("month must be between 1 and 12")
        start = f"{self.year}-{month:02d}-01"
        end = f"{self.year + 1}-01-01" if month == 12 else f"{self.year}-{month + 1:02d}-01"
        return {**self.filters, "starttime": start, "endtime": end}
