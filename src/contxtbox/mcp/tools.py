"""MCP-callable tool implementations."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from watchdog.observers.api import BaseObserver

from contxtbox import __version__
from contxtbox.config import AppConfig, default_config_toml
from contxtbox.core.context import ContextPuller
from contxtbox.core.health import HealthChecker
from contxtbox.core.indexer import Indexer
from contxtbox.core.preservation import PreservationStore
from contxtbox.core.reorg import Reorganizer
from contxtbox.core.watcher import start_workspace_watcher
from contxtbox.media.extractor import MediaExtractor
from contxtbox.utils.paths import resolve_workspace_path


class ToolService:
    """Application service used by CLI and MCP transports."""

    def __init__(self, config: AppConfig, watch: bool | None = None) -> None:
        """Initialize service dependencies."""
        self.config = config
        self.started_at = datetime.now(tz=UTC)
        self.watch_override = watch
        self.observer: BaseObserver | None = None
        self._prepare_root(index=True)

    def server_info(self) -> dict[str, Any]:
        """Return immutable MCP server process information."""
        return {
            "name": "contxtbox",
            "version": __version__,
            "root": str(self.config.root),
            "context_dir": str(self.config.context_dir),
            "config_path": str(self.config.config_path),
            "started_at": self.started_at.isoformat(),
            "root_lifecycle": "runtime-switchable-via-set_root",
            "restart_required_after_config_change": False,
            "watcher_enabled": self.observer is not None,
        }

    def set_root(self, root: str, index: bool = True) -> dict[str, Any]:
        """Switch the active context root at runtime.

        Args:
            root: New workspace root.
            index: Update the index immediately after switching.

        Returns:
            Updated server info and health report.
        """
        candidate = Path(root).expanduser().resolve()
        if not candidate.exists() or not candidate.is_dir():
            msg = f"root must be an existing directory: {root}"
            raise ValueError(msg)
        self._stop_watcher()
        self.config = AppConfig.for_root(candidate)
        self._prepare_root(index=index)
        return {"server_info": self.server_info(), "health": self.health()}

    def close(self) -> None:
        """Stop background resources."""
        self._stop_watcher()

    def _prepare_root(self, index: bool) -> None:
        """Initialize workspace runtime state and optional watcher."""
        self.config.context_dir.mkdir(parents=True, exist_ok=True)
        self.config.cache_dir.mkdir(parents=True, exist_ok=True)
        self.config.media_history_dir.mkdir(parents=True, exist_ok=True)
        if not self.config.config_path.exists():
            self.config.config_path.write_text(default_config_toml(self.config), encoding="utf-8")
            self.config = AppConfig.for_root(self.config.root)
        if index:
            Indexer(self.config).update()
        should_watch = (
            self.config.auto_watch if self.watch_override is None else self.watch_override
        )
        if should_watch:
            self.observer = start_workspace_watcher(
                self.config,
                debounce_seconds=self.config.debounce_seconds,
            )

    def _stop_watcher(self) -> None:
        if self.observer is None:
            return
        self.observer.stop()
        self.observer.join(timeout=5)
        self.observer = None

    def update_index(self) -> dict[str, Any]:
        """Update the workspace index."""
        index = Indexer(self.config).update()
        return {
            "root": index.root,
            "files": len(index.files),
            "updated_at": index.updated_at.isoformat(),
        }

    def health(self) -> dict[str, Any]:
        """Run operational readiness checks."""
        return HealthChecker(self.config).run()

    def search(self, query: str, limit: int = 10) -> list[dict[str, Any]]:
        """Search indexed files."""
        return [
            record.model_dump(mode="json") for record in Indexer(self.config).search(query, limit)
        ]

    def get_file(self, path: str, depth: str = "metadata") -> dict[str, Any]:
        """Return metadata or full extracted context for a workspace path."""
        resolved = resolve_workspace_path(self.config.root, path)
        if not resolved.exists():
            msg = f"path does not exist: {path}"
            raise FileNotFoundError(msg)
        if resolved.is_file() and depth == "full":
            return self.extract_media(path)
        data: dict[str, Any] = {
            "path": resolved.relative_to(self.config.root).as_posix(),
            "is_file": resolved.is_file(),
            "size": resolved.stat().st_size if resolved.is_file() else None,
        }
        if depth != "metadata" and resolved.is_dir():
            data["children"] = sorted(child.name for child in resolved.iterdir())
        return data

    def pull_context(self, task: str, limit: int = 5) -> str:
        """Pull task-relevant context."""
        return ContextPuller(self.config).pull(task, limit=limit)

    def extract_media(self, path: str, force: bool = False) -> dict[str, Any]:
        """Extract media context on demand."""
        return MediaExtractor(self.config).extract(path, force=force).model_dump(mode="json")

    def reorganize(self, instruction: str) -> dict[str, Any]:
        """Return a preview-only reorganization plan."""
        return Reorganizer(self.config).preview(instruction).model_dump(mode="json")

    def auto_preserve_context(
        self, summary: str, metadata: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        """Persist a compact chat summary."""
        return PreservationStore(self.config).preserve(summary, metadata)


def service_for_cwd(cwd: Path | None = None) -> ToolService:
    """Create a service for the current workspace."""
    return ToolService(AppConfig.for_root(cwd or Path.cwd()))
