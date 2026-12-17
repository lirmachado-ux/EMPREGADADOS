from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))

from lakehouse_sismico.config import PipelineConfig
from lakehouse_sismico.local_bronze import ingest_once


def main() -> None:
    parser = argparse.ArgumentParser(description="Simula Auto Loader localmente")
    parser.add_argument("--landing", type=Path, default=None)
    parser.add_argument("--bronze", type=Path, default=None)
    parser.add_argument("--checkpoint", type=Path, default=None)
    args = parser.parse_args()
    config = PipelineConfig()
    landing = args.landing or config.landing_root
    bronze = args.bronze or config.local_bronze
    checkpoint = args.checkpoint or config.local_checkpoint
    inserted = ingest_once(landing, bronze, checkpoint)
    print(f"linhas novas nesta execução: {inserted}")
    print(f"bronze: {bronze}")
    print(f"checkpoint: {checkpoint}")


if __name__ == "__main__":
    main()
