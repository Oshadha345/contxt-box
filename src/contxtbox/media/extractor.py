"""Permanent on-demand media extraction cache."""

from __future__ import annotations

import hashlib
from pathlib import Path

from contxtbox.config import AppConfig
from contxtbox.core.models import ExtractionResult, media_type_for
from contxtbox.media.audio import transcribe_audio
from contxtbox.media.chunkr import extract_with_chunkr
from contxtbox.media.image import extract_image_ocr
from contxtbox.media.markitdown import extract_with_markitdown
from contxtbox.media.video import transcribe_video
from contxtbox.storage.json_store import read_json, write_json
from contxtbox.utils.paths import relative_to_root, resolve_workspace_path

TEXT_SUFFIXES = {".md", ".txt", ".rst", ".json", ".yaml", ".yml", ".toml", ".xml", ".csv", ".py"}
CHUNKR_SUFFIXES = {".pdf"}


class MediaExtractor:
    """Extract file context only when requested and cache it permanently."""

    def __init__(self, config: AppConfig) -> None:
        """Initialize the extractor."""
        self.config = config

    def _cache_path(self, path: Path) -> Path:
        rel = relative_to_root(self.config.root, path)
        key = hashlib.sha256(rel.encode("utf-8")).hexdigest()
        return self.config.cache_dir / f"{key}.json"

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
            return ExtractionResult.model_validate(read_json(cache_path, {}))

        rel = relative_to_root(self.config.root, path)
        media_type = media_type_for(path)
        suffix = path.suffix.lower()
        if suffix in TEXT_SUFFIXES and path.stat().st_size <= self.config.max_inline_bytes:
            content = path.read_text(encoding="utf-8", errors="replace")
            extractor = "text-inline"
        elif suffix in CHUNKR_SUFFIXES:
            try:
                content = extract_with_chunkr(path)
                extractor = "chunkr"
            except RuntimeError:
                content = extract_with_markitdown(path)
                extractor = "markitdown"
        elif media_type == "image":
            try:
                content = extract_image_ocr(path)
                extractor = "pytesseract"
            except RuntimeError:
                content = extract_with_markitdown(path)
                extractor = "markitdown"
        elif media_type == "audio":
            content = transcribe_audio(path, model_name=self.config.whisper_model)
            extractor = "faster-whisper"
        elif media_type == "video":
            content = transcribe_video(path, model_name=self.config.whisper_model)
            extractor = "ffmpeg+faster-whisper"
        elif media_type in {"document", "binary"}:
            content = extract_with_markitdown(path)
            extractor = "markitdown"
        else:
            content = path.read_text(encoding="utf-8", errors="replace")
            extractor = "text-fallback"

        result = ExtractionResult(
            path=rel,
            extractor=extractor,
            content=content,
            metadata={"media_type": media_type, "source": "local-cache"},
        )
        write_json(cache_path, result.model_dump(mode="json"))
        return result
