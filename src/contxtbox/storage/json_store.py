"""Small durable JSON/JSONL store helpers."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import orjson


def read_json(path: Path, default: Any) -> Any:
    """Read JSON from disk, returning default when the file is absent."""
    if not path.exists():
        return default
    return orjson.loads(path.read_bytes())


def write_json(path: Path, data: Any) -> None:
    """Atomically write JSON data."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(f"{path.suffix}.tmp")
    tmp.write_bytes(orjson.dumps(data, option=orjson.OPT_INDENT_2 | orjson.OPT_SORT_KEYS))
    tmp.replace(path)


def append_jsonl(path: Path, data: dict[str, Any]) -> None:
    """Append one JSON object to a JSONL file."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("ab") as file:
        file.write(orjson.dumps(data))
        file.write(b"\n")
