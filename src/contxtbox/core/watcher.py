"""Watchdog-powered index updates."""

from __future__ import annotations

import threading
import time
from pathlib import Path

import structlog
from watchdog.events import FileSystemEvent, FileSystemEventHandler
from watchdog.observers import Observer
from watchdog.observers.api import BaseObserver

from contxtbox.config import AppConfig
from contxtbox.core.indexer import Indexer
from contxtbox.utils.paths import should_skip

LOGGER = structlog.get_logger(__name__)


class DebouncedIndexHandler(FileSystemEventHandler):
    """Debounce filesystem events into incremental index updates."""

    def __init__(self, config: AppConfig, debounce_seconds: float = 2.0) -> None:
        """Initialize the handler."""
        self.config = config
        self.debounce_seconds = debounce_seconds
        self._timer: threading.Timer | None = None
        self._lock = threading.Lock()

    def on_any_event(self, event: FileSystemEvent) -> None:
        """Schedule indexing after a relevant filesystem event."""
        event_path = Path(str(event.src_path))
        if should_skip(
            event_path,
            self.config.root,
            self.config.context_dir_name,
            self.config.ignored_dirs,
        ):
            return
        with self._lock:
            if self._timer is not None:
                self._timer.cancel()
            self._timer = threading.Timer(self.debounce_seconds, self._update_index)
            self._timer.daemon = True
            self._timer.start()

    def _update_index(self) -> None:
        try:
            Indexer(self.config).update()
        except Exception as exc:
            LOGGER.exception("watch_index_failed", error=str(exc))


def start_workspace_watcher(
    config: AppConfig,
    debounce_seconds: float = 2.0,
) -> BaseObserver:
    """Start a non-blocking watchdog observer for a workspace."""
    handler = DebouncedIndexHandler(config, debounce_seconds=debounce_seconds)
    observer = Observer()
    observer.schedule(handler, str(config.root), recursive=True)
    observer.start()
    LOGGER.info("watch_started", root=str(config.root), debounce_seconds=debounce_seconds)
    return observer


def watch_workspace(config: AppConfig, debounce_seconds: float = 2.0) -> None:
    """Run a blocking watchdog observer for a workspace."""
    observer = start_workspace_watcher(config, debounce_seconds=debounce_seconds)
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
    observer.join()
