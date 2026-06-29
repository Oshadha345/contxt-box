"""Shared domain models."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field


def utc_now() -> datetime:
    """Return a timezone-aware UTC timestamp."""
    return datetime.now(tz=UTC)


class FileRecord(BaseModel):
    """Indexed metadata for a workspace file."""

    model_config = ConfigDict(frozen=True)

    path: str
    size: int
    modified_ns: int
    suffix: str
    media_type: str
    sha256: str
    extracted: bool = False
    summary: str | None = None


class WorkspaceIndex(BaseModel):
    """Persistent workspace index."""

    model_config = ConfigDict(frozen=True)

    version: int = 1
    root: str
    updated_at: datetime = Field(default_factory=utc_now)
    files: dict[str, FileRecord] = Field(default_factory=dict)


class ExtractionResult(BaseModel):
    """Normalized extraction output."""

    model_config = ConfigDict(frozen=True)

    path: str
    extractor: str
    content: str
    metadata: dict[str, str] = Field(default_factory=dict)
    cached_at: datetime = Field(default_factory=utc_now)


class ReorgOperation(BaseModel):
    """One proposed reorganization operation."""

    model_config = ConfigDict(frozen=True)

    source: str
    destination: str
    reason: str


class ReorgPlan(BaseModel):
    """Preview-only reorganization plan."""

    model_config = ConfigDict(frozen=True)

    instruction: str
    operations: list[ReorgOperation]


def media_type_for(path: Path) -> str:
    """Classify a file into a broad media type."""
    suffix = path.suffix.lower()
    suffix_groups = {
        "code": {".py", ".js", ".ts", ".tsx", ".jsx", ".go", ".rs", ".java", ".cs", ".rb"},
        "text": {".md", ".txt", ".rst", ".json", ".yaml", ".yml", ".toml", ".xml", ".csv"},
        "document": {".pdf", ".docx", ".pptx", ".xlsx", ".html", ".htm"},
        "image": {".png", ".jpg", ".jpeg", ".webp", ".tiff", ".bmp", ".gif"},
        "audio": {".mp3", ".wav", ".m4a", ".flac", ".ogg"},
        "video": {".mp4", ".mov", ".mkv", ".webm", ".avi"},
    }
    for media_type, suffixes in suffix_groups.items():
        if suffix in suffixes:
            return media_type
    return "binary"
