"""Lazy workspace indexing."""

from __future__ import annotations

import hashlib
from pathlib import Path

import structlog
from pydantic import ValidationError

from contxtbox.config import AppConfig
from contxtbox.core.models import FileRecord, FolderRecord, WorkspaceIndex, media_type_for, utc_now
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
            {
                "version": self.config.cache_version,
                "root": str(self.config.root),
                "folders": {},
                "files": {},
            },
        )
        try:
            index = WorkspaceIndex.model_validate(data)
        except ValidationError:
            return WorkspaceIndex(
                version=self.config.cache_version,
                root=str(self.config.root),
                folders={},
                files={},
            )
        if index.version != self.config.cache_version:
            return WorkspaceIndex(
                version=self.config.cache_version,
                root=str(self.config.root),
                folders={},
                files={},
            )
        return index

    def update(self) -> WorkspaceIndex:
        """Scan the workspace and update lazy metadata records."""
        files = self._workspace_files()
        folders = self._summarize_folders(files)
        records: dict[str, FileRecord] = {}
        previous = self.load().files
        for path in files:
            stat = path.stat()
            rel = relative_to_root(self.config.root, path)
            old = previous.get(rel)
            if old and old.size == stat.st_size and old.mtime == stat.st_mtime:
                records[rel] = old
                continue
            folder_path = path.parent.relative_to(self.config.root).as_posix()
            if folder_path == ".":
                folder_path = ""
            neighbors = self._neighbors(path)
            folder_record = folders.get(folder_path)
            parent_summary = folder_record.summary if folder_record is not None else None
            records[rel] = FileRecord(
                rel_path=rel,
                filename=path.name,
                folder_path=folder_path,
                mtime=stat.st_mtime,
                size=stat.st_size,
                file_type=path.suffix.lower().lstrip(".") or "none",
                neighbors=neighbors,
                parent_folder_summary=parent_summary,
                last_indexed=utc_now(),
                context_summary=self._file_summary(path, folder_path, neighbors, parent_summary),
                suffix=path.suffix.lower(),
                media_type=media_type_for(path),
                sha256=_sha256(path),
            )
        index = WorkspaceIndex(
            version=self.config.cache_version,
            root=str(self.config.root),
            updated_at=utc_now(),
            folders=folders,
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
            haystack = (
                f"{record.rel_path} {record.media_type} {record.context_summary} "
                f"{record.parent_folder_summary or ''}"
            ).lower()
            score = sum(1 for term in terms if term in haystack)
            if score:
                scored.append((score, record))
        scored.sort(key=lambda item: (-item[0], item[1].rel_path))
        return [record for _, record in scored[:limit]]

    def _workspace_files(self) -> list[Path]:
        """Return all indexable files in deterministic priority order."""
        files = [
            path
            for path in self.config.root.rglob("*")
            if path.is_file()
            and not should_skip(
                path,
                self.config.root,
                self.config.context_dir_name,
                self.config.ignored_dirs,
            )
        ]
        return sorted(
            files,
            key=lambda path: (
                self._priority_rank(
                    relative_to_root(self.config.root, path),
                    self.config.priority_folders,
                ),
                relative_to_root(self.config.root, path).lower(),
            ),
        )

    @staticmethod
    def _priority_rank(rel_path: str, priority: tuple[str, ...]) -> int:
        lowered = rel_path.lower()
        for rank, prefix in enumerate(priority):
            if lowered.startswith(prefix):
                return rank
        return len(priority)

    def _neighbors(self, path: Path) -> list[str]:
        """Return up to 10 sibling files for free context cues."""
        siblings = [
            sibling.name
            for sibling in path.parent.iterdir()
            if sibling.is_file()
            and sibling != path
            and not should_skip(
                sibling,
                self.config.root,
                self.config.context_dir_name,
                self.config.ignored_dirs,
            )
        ]
        return sorted(siblings, key=str.lower)[: self.config.max_neighbors]

    def _summarize_folders(self, files: list[Path]) -> dict[str, FolderRecord]:
        """Create lightweight deterministic folder summaries."""
        grouped: dict[str, list[str]] = {}
        for path in files:
            folder = path.parent.relative_to(self.config.root).as_posix()
            if folder == ".":
                folder = ""
            grouped.setdefault(folder, []).append(path.name)

        folders: dict[str, FolderRecord] = {}
        for folder, filenames in grouped.items():
            top_files = sorted(filenames, key=str.lower)[:12]
            name = Path(folder).name if folder else self.config.root.name
            folders[folder] = FolderRecord(
                rel_path=folder,
                name=name,
                top_level_files=top_files,
                summary=self._folder_summary(name, top_files),
                updated_at=utc_now(),
            )
        return folders

    @staticmethod
    def _folder_summary(name: str, top_files: list[str]) -> str:
        """Summarize folder purpose from name and top-level files only."""
        sample = ", ".join(top_files[:5]) if top_files else "no top-level files"
        return f"Folder '{name}' appears to group related project material such as {sample}."

    @staticmethod
    def _file_summary(
        path: Path,
        folder_path: str,
        neighbors: list[str],
        parent_folder_summary: str | None,
    ) -> str:
        """Summarize likely file purpose from filename, folder, and neighbors only."""
        folder_label = folder_path or "workspace root"
        neighbor_sample = ", ".join(neighbors[:7]) if neighbors else "no close sibling files"
        parent_hint = f" Parent context: {parent_folder_summary}" if parent_folder_summary else ""
        return (
            f"{path.name} is likely related to '{folder_label}' and nearby files "
            f"({neighbor_sample}).{parent_hint}"
        )
