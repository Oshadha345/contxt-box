"""Chat context preservation."""

from __future__ import annotations

from typing import Any

from contxtbox.config import AppConfig
from contxtbox.core.models import utc_now
from contxtbox.storage.json_store import append_jsonl


class PreservationStore:
    """Persist compact high-level chat context."""

    def __init__(self, config: AppConfig) -> None:
        """Initialize the preservation store."""
        self.config = config

    def preserve(self, summary: str, metadata: dict[str, Any] | None = None) -> dict[str, Any]:
        """Append a durable context summary.

        Args:
            summary: High-level summary to preserve.
            metadata: Optional structured metadata.

        Returns:
            Stored record.
        """
        record: dict[str, Any] = {
            "timestamp": utc_now().isoformat(),
            "summary": summary.strip(),
            "metadata": metadata or {},
        }
        append_jsonl(self.config.preservation_path, record)
        self.config.context_path.parent.mkdir(parents=True, exist_ok=True)
        with self.config.context_path.open("a", encoding="utf-8") as file:
            file.write(f"\n## {record['timestamp']}\n\n{record['summary']}\n")
        return record
