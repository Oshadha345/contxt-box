"""Lazy workspace indexing."""

from __future__ import annotations

import hashlib
from pathlib import Path

import structlog

from contxtbox.config import AppConfig
from contxtbox.core.models import FileRecord, WorkspaceIndex, media_type_for, utc_now
from contxtbox.storage.json_store import read_json, write_json
from contxtbox.utils.paths import relative_to_root, should_skip

LOGGER = structlog.get_logger(__name__)


def _sha256(path: Path, chunk_size: int = 1024 * 1024) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        while chunk := file.read(chunk_size):
            digest.update(chunk)
    return digest.hexdigest()


class Indexer:
    """Build and persist a cheap file metadata index."""

    def __init__(self, config: AppConfig) -> None:
        """Initialize the indexer."""
        self.config = config

    def load(self) -> WorkspaceIndex:
        """Load the existing workspace index."""
        data = read_json(
            self.config.index_path,
            {"version": self.config.cache_version, "root": str(self.config.root), "files": {}},
        )
        return WorkspaceIndex.model_validate(data)

    def update(self) -> WorkspaceIndex:
        """Scan the workspace and update lazy metadata records."""
        records: dict[str, FileRecord] = {}
        previous = self.load().files
        for path in self.config.root.rglob("*"):
            skipped = should_skip(path, self.config.root, self.config.context_dir_name)
            if not path.is_file() or skipped:
                continue
            stat = path.stat()
            rel = relative_to_root(self.config.root, path)
            old = previous.get(rel)
            if old and old.size == stat.st_size and old.modified_ns == stat.st_mtime_ns:
                records[rel] = old
                continue
            records[rel] = FileRecord(
                path=rel,
                size=stat.st_size,
                modified_ns=stat.st_mtime_ns,
                suffix=path.suffix.lower(),
                media_type=media_type_for(path),
                sha256=_sha256(path),
            )
        index = WorkspaceIndex(
            version=self.config.cache_version,
            root=str(self.config.root),
            updated_at=utc_now(),
            files=records,
        )
        write_json(self.config.index_path, index.model_dump(mode="json"))
        LOGGER.info("index_updated", root=str(self.config.root), files=len(records))
        return index

    def search(self, query: str, limit: int = 10) -> list[FileRecord]:
        """Search indexed metadata with a simple token scorer."""
        terms = {term.lower() for term in query.split() if term.strip()}
        if not terms:
            return []
        scored: list[tuple[int, FileRecord]] = []
        for record in self.load().files.values():
            haystack = f"{record.path} {record.media_type} {record.summary or ''}".lower()
            score = sum(1 for term in terms if term in haystack)
            if score:
                scored.append((score, record))
        scored.sort(key=lambda item: (-item[0], item[1].path))
        return [record for _, record in scored[:limit]]
