"""Production health checks for ConTXT BOX."""

from __future__ import annotations

import importlib.util
from typing import Any

from contxtbox.config import AppConfig
from contxtbox.core.indexer import Indexer
from contxtbox.storage.json_store import read_json


def _module_available(name: str) -> bool:
    return importlib.util.find_spec(name) is not None


def _check(name: str, ok: bool, message: str, severity: str = "error") -> dict[str, Any]:
    return {"name": name, "ok": ok, "severity": severity, "message": message}


class HealthChecker:
    """Run deterministic operational readiness checks."""

    def __init__(self, config: AppConfig) -> None:
        """Initialize the checker."""
        self.config = config

    def run(self) -> dict[str, Any]:
        """Run all health checks.

        Returns:
            Machine-readable health report.
        """
        checks = [
            self._root_check(),
            self._context_dir_check(),
            self._config_file_check(),
            self._write_check(),
            self._mcp_check(),
            self._watchdog_check(),
            self._markitdown_check(),
            self._docling_check(),
            self._index_schema_check(),
        ]
        extraction = self._extraction_summary()
        has_error = any(not item["ok"] and item["severity"] == "error" for item in checks)
        has_warning = any(not item["ok"] and item["severity"] == "warning" for item in checks)
        status = "fail" if has_error else "warn" if has_warning else "ok"
        return {
            "status": status,
            "root": str(self.config.root),
            "context_dir": str(self.config.context_dir),
            "checks": checks,
            "config": self._config_summary(),
            "index": self._index_summary(),
            "extractions": extraction,
        }

    def _root_check(self) -> dict[str, Any]:
        ok = self.config.root.exists() and self.config.root.is_dir()
        return _check("root_readable", ok, f"workspace root is {'readable' if ok else 'missing'}")

    def _context_dir_check(self) -> dict[str, Any]:
        ok = self.config.context_dir.exists() and self.config.context_dir.is_dir()
        return _check(
            "context_dir",
            ok,
            ".contextbox exists" if ok else "run `contxtbox init --root <path>`",
            severity="warning",
        )

    def _write_check(self) -> dict[str, Any]:
        if not self.config.context_dir.exists():
            return _check(
                "context_dir_writable",
                False,
                ".contextbox missing; run init before write checks",
                severity="warning",
            )
        try:
            probe = self.config.context_dir / ".healthcheck"
            probe.write_text("ok", encoding="utf-8")
            probe.unlink(missing_ok=True)
        except OSError as exc:
            return _check("context_dir_writable", False, f".contextbox is not writable: {exc}")
        return _check("context_dir_writable", True, ".contextbox is writable")

    def _config_file_check(self) -> dict[str, Any]:
        ok = self.config.config_path.exists()
        return _check(
            "config_file",
            ok,
            "config.toml exists" if ok else "config.toml missing; run init",
            severity="warning",
        )

    def _mcp_check(self) -> dict[str, Any]:
        ok = _module_available("mcp.server.fastmcp")
        return _check("mcp", ok, "MCP server import available" if ok else "mcp package missing")

    def _watchdog_check(self) -> dict[str, Any]:
        ok = _module_available("watchdog.observers")
        return _check("watchdog", ok, "watchdog available" if ok else "watchdog missing")

    def _markitdown_check(self) -> dict[str, Any]:
        ok = _module_available("markitdown")
        return _check(
            "markitdown",
            ok,
            "MarkItDown available" if ok else "install media extra for MarkItDown",
            severity="warning",
        )

    def _docling_check(self) -> dict[str, Any]:
        ok = _module_available("docling")
        return _check(
            "docling",
            ok,
            "Docling available" if ok else "install media extra for Docling",
            severity="warning",
        )

    def _index_schema_check(self) -> dict[str, Any]:
        if not self.config.index_path.exists():
            return _check(
                "index_schema",
                False,
                "index.json missing; run index",
                severity="warning",
            )
        try:
            index = Indexer(self.config).load()
        except Exception as exc:
            return _check("index_schema", False, f"index.json invalid: {exc}")
        ok = index.version == self.config.cache_version
        return _check(
            "index_schema",
            ok,
            f"index schema version {index.version}" if ok else "index schema requires rebuild",
        )

    def _index_summary(self) -> dict[str, Any]:
        if not self.config.index_path.exists():
            return {"exists": False, "files": 0, "folders": 0, "updated_at": None}
        index = Indexer(self.config).load()
        return {
            "exists": True,
            "version": index.version,
            "files": len(index.files),
            "folders": len(index.folders),
            "updated_at": index.updated_at.isoformat(),
        }

    def _config_summary(self) -> dict[str, Any]:
        return {
            "path": str(self.config.config_path),
            "exists": self.config.config_path.exists(),
            "extraction_engine": self.config.extraction_engine,
            "large_file_bytes": self.config.large_file_bytes,
            "max_inline_bytes": self.config.max_inline_bytes,
            "max_neighbors": self.config.max_neighbors,
            "debounce_seconds": self.config.debounce_seconds,
            "ignored_dirs": list(self.config.ignored_dirs),
            "priority_folders": list(self.config.priority_folders),
        }

    def _extraction_summary(self) -> dict[str, Any]:
        if not self.config.index_path.exists():
            return {"total": 0, "by_status": {}, "recent_warnings": []}
        raw = read_json(self.config.index_path, {})
        files = raw.get("files", {})
        by_status: dict[str, int] = {}
        recent_warnings: list[dict[str, Any]] = []
        for rel_path, record in files.items():
            if not isinstance(record, dict):
                continue
            status = record.get("extraction_status")
            if isinstance(status, str):
                by_status[status] = by_status.get(status, 0) + 1
            warnings = record.get("extraction_warnings")
            if isinstance(warnings, list) and warnings:
                recent_warnings.append(
                    {"path": rel_path, "status": status, "warnings": warnings[:3]}
                )
        return {
            "total": sum(by_status.values()),
            "by_status": by_status,
            "recent_warnings": recent_warnings[-10:],
        }
