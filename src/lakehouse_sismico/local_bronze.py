from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable


def discover_files(landing: Path) -> list[Path]:
    return sorted(landing.glob("ano=*/mes=*.geojson"))


def load_checkpoint(path: Path) -> set[str]:
    if not path.exists():
        return set()
    payload = json.loads(path.read_text(encoding="utf-8"))
    return set(payload.get("processed_files", []))


def write_checkpoint(path: Path, processed: set[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".part")
    temporary.write_text(json.dumps({"processed_files": sorted(processed)}, indent=2), encoding="utf-8")
    temporary.replace(path)


def ingest_once(landing: Path, bronze: Path, checkpoint: Path) -> int:
    processed = load_checkpoint(checkpoint)
    candidates = discover_files(landing)
    new_files = [item for item in candidates if str(item) not in processed]
    if not new_files:
        return 0

    bronze.parent.mkdir(parents=True, exist_ok=True)
    rows: list[str] = []
    now = datetime.now(timezone.utc).isoformat()
    for source in new_files:
        payload = json.loads(source.read_text(encoding="utf-8"))
        row = {
            **payload,
            "ano": source.parent.name.split("=", 1)[1],
            "_ingested_at": now,
            "_source_file": str(source),
        }
        rows.append(json.dumps(row, ensure_ascii=False))

    with bronze.open("a", encoding="utf-8") as stream:
        for row in rows:
            stream.write(row + "\n")
    processed.update(str(item) for item in new_files)
    write_checkpoint(checkpoint, processed)
    return len(new_files)


def bronze_rows(bronze: Path) -> Iterable[dict]:
    if not bronze.exists():
        return []
    return (json.loads(line) for line in bronze.read_text(encoding="utf-8").splitlines() if line)
