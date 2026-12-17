from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))

from lakehouse_sismico.config import PipelineConfig
from lakehouse_sismico.extract import extract_year
from lakehouse_sismico.usgs import USGSClient


def main() -> None:
    parser = argparse.ArgumentParser(description="Extrai eventos USGS para a landing local")
    parser.add_argument("--year", type=int, default=2025)
    parser.add_argument("--min-magnitude", type=float, default=2.5)
    args = parser.parse_args()
    config = PipelineConfig(year=args.year, min_magnitude=args.min_magnitude)
    client = USGSClient(config)
    total = 0

    def report(result):
        nonlocal total
        total += result.received
        print(f"✓ {result.year}-{result.month:02d}  {result.expected:>6,}  {result.received:>6,}".replace(",", "."))

    print("          /count  recebidos")
    extract_year(config, client, on_result=report)
    print(f"total  {total:,} eventos".replace(",", "."))
    print(f"landing: {config.landing_year}")


if __name__ == "__main__":
    main()
