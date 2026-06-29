"""Task-oriented context retrieval."""

from __future__ import annotations

from contxtbox.config import AppConfig
from contxtbox.core.indexer import Indexer
from contxtbox.media.extractor import MediaExtractor


class ContextPuller:
    """Build compact context bundles for an agent task."""

    def __init__(self, config: AppConfig) -> None:
        """Initialize the context puller."""
        self.config = config

    def pull(self, task: str, limit: int = 5) -> str:
        """Return a token-conscious context block for a task."""
        records = Indexer(self.config).search(task, limit=limit)
        extractor = MediaExtractor(self.config)
        blocks: list[str] = []
        for record in records:
            try:
                extracted = extractor.extract(record.rel_path)
                content = extracted.content[:4000]
            except Exception as exc:
                content = f"Extraction failed: {exc}"
            blocks.append(f"## {record.rel_path}\n\n{content}")
        return "\n\n---\n\n".join(blocks)
