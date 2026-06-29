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

    rel_path: str
    filename: str
    folder_path: str
    mtime: float
    size: int
    file_type: str
    neighbors: list[str] = Field(default_factory=list)
    parent_folder_summary: str | None = None
    last_indexed: datetime = Field(default_factory=utc_now)
    context_summary: str
    suffix: str
    media_type: str
    sha256: str
    extracted_at: datetime | None = None
    context_ref: str | None = None
    extraction_method: str | None = None
    extraction_status: str | None = None
    extraction_warnings: list[str] = Field(default_factory=list)
    extraction_duration_seconds: float | None = None


class FolderRecord(BaseModel):
    """Indexed lightweight summary for a folder."""

    model_config = ConfigDict(frozen=True)

    rel_path: str
    name: str
    top_level_files: list[str] = Field(default_factory=list)
    summary: str
    updated_at: datetime = Field(default_factory=utc_now)


class WorkspaceIndex(BaseModel):
    """Persistent workspace index."""

    model_config = ConfigDict(frozen=True)

    version: int = 1
    root: str
    updated_at: datetime = Field(default_factory=utc_now)
    folders: dict[str, FolderRecord] = Field(default_factory=dict)
    files: dict[str, FileRecord] = Field(default_factory=dict)


class ExtractionResult(BaseModel):
    """Normalized extraction output."""

    model_config = ConfigDict(frozen=True)

    path: str
    extractor: str
    status: str
    warnings: list[str] = Field(default_factory=list)
    duration_seconds: float
    content: str
    context_ref: str
    metadata: dict[str, str | int | float | bool] = Field(default_factory=dict)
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
    }
    for media_type, suffixes in suffix_groups.items():
        if suffix in suffixes:
            return media_type
    return "binary"
