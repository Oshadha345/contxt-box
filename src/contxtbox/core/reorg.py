"""Preview-only workspace reorganization planning."""

from __future__ import annotations

from pathlib import Path

from contxtbox.config import AppConfig
from contxtbox.core.indexer import Indexer
from contxtbox.core.models import ReorgOperation, ReorgPlan


class Reorganizer:
    """Create deterministic, preview-only reorganization plans."""

    def __init__(self, config: AppConfig) -> None:
        """Initialize the reorganizer."""
        self.config = config

    def preview(self, instruction: str) -> ReorgPlan:
        """Return a conservative reorganization preview without moving files."""
        files = Indexer(self.config).load().files.values()
        operations: list[ReorgOperation] = []
        for record in files:
            group = record.media_type
            destination = Path("organized") / group / Path(record.rel_path).name
            if Path(record.rel_path).as_posix() != destination.as_posix():
                operations.append(
                    ReorgOperation(
                        source=record.rel_path,
                        destination=destination.as_posix(),
                        reason=f"group by media type '{group}'",
                    )
                )
        return ReorgPlan(instruction=instruction, operations=operations[:100])
