"""Media extraction adapter models."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class EngineResult(BaseModel):
    """Output returned by one strict extraction engine."""

    model_config = ConfigDict(frozen=True)

    content: str
    status: str = "success"
    warnings: list[str] = Field(default_factory=list)


class SidecarAudit(BaseModel):
    """Audit fields written to extraction sidecars."""

    model_config = ConfigDict(frozen=True)

    rel_path: str
    extractor: str
    status: str
    duration_seconds: float
    warnings: list[str] = Field(default_factory=list)
