"""Configuration models for ConTXT BOX."""

from __future__ import annotations

from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field


class AppConfig(BaseModel):
    """Runtime configuration for a ConTXT BOX workspace."""

    model_config = ConfigDict(frozen=True)

    root: Path
    context_dir_name: str = ".contextbox"
    max_inline_bytes: int = Field(default=512_000, ge=1)
    cache_version: int = Field(default=1, ge=1)
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    whisper_model: str = "base"

    @property
    def context_dir(self) -> Path:
        """Return the workspace-local runtime directory."""
        return self.root / self.context_dir_name

    @property
    def index_path(self) -> Path:
        """Return the persistent index path."""
        return self.context_dir / "index.json"

    @property
    def cache_dir(self) -> Path:
        """Return the permanent extraction cache directory."""
        return self.context_dir / "cache"

    @property
    def preservation_path(self) -> Path:
        """Return the chat preservation log path."""
        return self.context_dir / "preservation.jsonl"

    @classmethod
    def for_root(cls, root: Path | str) -> AppConfig:
        """Build config for a workspace root.

        Args:
            root: Workspace path.

        Returns:
            Frozen application configuration.
        """
        return cls(root=Path(root).expanduser().resolve())
