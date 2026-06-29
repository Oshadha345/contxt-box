"""Permanent on-demand media extraction cache."""

from __future__ import annotations

import re
from pathlib import Path
from time import perf_counter

from contxtbox.config import AppConfig
from contxtbox.core.indexer import Indexer
from contxtbox.core.models import ExtractionResult, FileRecord, media_type_for, utc_now
from contxtbox.media.docling import extract_with_docling
from contxtbox.media.markitdown import extract_with_markitdown
from contxtbox.media.models import EngineResult, SidecarAudit
from contxtbox.storage.json_store import write_json
from contxtbox.utils.paths import relative_to_root, resolve_workspace_path

TEXT_SUFFIXES = {".md", ".txt", ".rst", ".json", ".yaml", ".yml", ".toml", ".xml", ".csv", ".py"}
DOCUMENT_IMAGE_TYPES = {"document", "image"}


class MediaExtractor:
    """Extract file context only when requested and cache it permanently."""

    def __init__(self, config: AppConfig) -> None:
        """Initialize the extractor."""
        self.config = config

    def _cache_path(self, path: Path) -> Path:
        rel = relative_to_root(self.config.root, path)
        sanitized = re.sub(r"[^A-Za-z0-9_.-]+", "__", rel).strip("._")
        return self.config.media_history_dir / f"{sanitized}.context.md"

    def extract(self, candidate: str | Path, force: bool = False) -> ExtractionResult:
        """Extract content from a file.

        Args:
            candidate: Workspace-relative or absolute file path.
            force: Recompute even when cached.

        Returns:
            Normalized extraction result.
        """
        path = resolve_workspace_path(self.config.root, candidate)
        if not path.is_file():
            msg = f"not a file: {candidate}"
            raise FileNotFoundError(msg)
        cache_path = self._cache_path(path)
        if cache_path.exists() and not force:
            rel = relative_to_root(self.config.root, path)
            record = Indexer(self.config).load().files.get(rel)
            extractor = (
                record.extraction_method if record and record.extraction_method else "cached"
            )
            status = record.extraction_status if record and record.extraction_status else "cached"
            duration = (
                record.extraction_duration_seconds
                if record and record.extraction_duration_seconds is not None
                else 0.0
            )
            return ExtractionResult(
                path=rel,
                extractor=extractor,
                status=status,
                warnings=record.extraction_warnings if record else [],
                duration_seconds=duration,
                content=cache_path.read_text(encoding="utf-8", errors="replace"),
                context_ref=relative_to_root(self.config.root, cache_path),
                metadata={"source": "sidecar-cache", "cached": True},
            )

        rel = relative_to_root(self.config.root, path)
        media_type = media_type_for(path)
        suffix = path.suffix.lower()
        started = perf_counter()
        status = "success"
        extraction_warnings: list[str] = []
        if path.stat().st_size > self.config.large_file_bytes:
            content = self._large_file_metadata(path)
            extractor = "metadata-only"
            status = "metadata-only"
        elif suffix in TEXT_SUFFIXES and path.stat().st_size <= self.config.max_inline_bytes:
            content = path.read_text(encoding="utf-8", errors="replace")
            extractor = "text-inline"
        elif media_type in DOCUMENT_IMAGE_TYPES:
            extractor = self._method_for(path)
            engine_result = self._extract_with_engine(path, extractor)
            content = engine_result.content
            status = engine_result.status
            extraction_warnings = engine_result.warnings
        else:
            content = self._metadata_only(path)
            extractor = "metadata-only"
            status = "metadata-only"
        duration_seconds = round(perf_counter() - started, 3)

        cache_path.parent.mkdir(parents=True, exist_ok=True)
        cache_path.write_text(
            self._sidecar_content(
                SidecarAudit(
                    rel_path=rel,
                    extractor=extractor,
                    status=status,
                    duration_seconds=duration_seconds,
                    warnings=extraction_warnings,
                ),
                content,
            ),
            encoding="utf-8",
        )
        result = ExtractionResult(
            path=rel,
            extractor=extractor,
            status=status,
            warnings=extraction_warnings,
            duration_seconds=duration_seconds,
            content=cache_path.read_text(encoding="utf-8", errors="replace"),
            context_ref=relative_to_root(self.config.root, cache_path),
            metadata={
                "media_type": media_type,
                "source": "sidecar-cache",
                "size": path.stat().st_size,
            },
        )
        self._mark_extracted(rel, result)
        return result

    def _method_for(self, path: Path) -> str:
        """Return the strict extraction engine for a path."""
        media_type = media_type_for(path)
        is_supported_text = path.suffix.lower() in TEXT_SUFFIXES
        if media_type not in DOCUMENT_IMAGE_TYPES and not is_supported_text:
            return "metadata-only"
        return self.config.extraction_engine

    @staticmethod
    def _extract_with_engine(path: Path, engine: str) -> EngineResult:
        """Extract with exactly one configured engine."""
        if engine == "docling":
            return extract_with_docling(path)
        if engine == "markitdown":
            return extract_with_markitdown(path)
        msg = f"unsupported extraction engine: {engine}"
        raise ValueError(msg)

    def _mark_extracted(self, rel_path: str, result: ExtractionResult) -> None:
        """Update index extraction references after successful sidecar write."""
        index = Indexer(self.config).load()
        record = index.files.get(rel_path)
        if record is None:
            return
        updated = FileRecord(
            **{
                **record.model_dump(),
                "extracted_at": utc_now(),
                "context_ref": result.context_ref,
                "extraction_method": result.extractor,
                "extraction_status": result.status,
                "extraction_warnings": result.warnings,
                "extraction_duration_seconds": result.duration_seconds,
            }
        )
        files = {**index.files, rel_path: updated}
        new_index = index.model_copy(update={"files": files, "updated_at": utc_now()})
        write_json(self.config.index_path, new_index.model_dump(mode="json"))

    @staticmethod
    def _sidecar_content(audit: SidecarAudit, content: str) -> str:
        """Build a durable Markdown sidecar."""
        warnings_block = "\n".join(f"- {warning}" for warning in audit.warnings)
        if not warnings_block:
            warnings_block = "- none"
        return (
            f"# Context: {audit.rel_path}\n\n"
            f"- extraction_method: {audit.extractor}\n"
            f"- extraction_status: {audit.status}\n"
            f"- extraction_duration_seconds: {audit.duration_seconds}\n\n"
            "## Warnings\n\n"
            f"{warnings_block}\n\n"
            "---\n\n"
            f"{content}\n"
        )

    @staticmethod
    def _metadata_only(path: Path) -> str:
        """Return metadata-only context for unsupported or binary files."""
        stat = path.stat()
        return f"{path.name} is stored as metadata only. Size: {stat.st_size} bytes."

    def _large_file_metadata(self, path: Path) -> str:
        """Return metadata-only context for large files."""
        stat = path.stat()
        return (
            f"{path.name} is larger than the {self.config.large_file_bytes} byte extraction limit. "
            f"Only metadata was cached. Size: {stat.st_size} bytes."
        )
