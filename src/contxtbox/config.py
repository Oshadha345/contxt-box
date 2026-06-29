"""Configuration models for ConTXT BOX."""

from __future__ import annotations

import tomllib
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field

DEFAULT_IGNORED_DIRS = (
    ".git",
    ".hg",
    ".svn",
    ".venv",
    "venv",
    "__pycache__",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    "node_modules",
)

DEFAULT_PRIORITY_FOLDERS = (
    "codebases/",
    "research/",
    "specs/",
    "decisions/",
    "assets/images/",
)


class AppConfig(BaseModel):
    """Runtime configuration for a ConTXT BOX workspace."""

    model_config = ConfigDict(frozen=True)

    root: Path
    context_dir_name: str = ".contextbox"
    max_inline_bytes: int = Field(default=512_000, ge=1)
    large_file_bytes: int = Field(default=50_000_000, ge=1)
    max_neighbors: int = Field(default=10, ge=0, le=50)
    debounce_seconds: float = Field(default=2.0, ge=0.5, le=60.0)
    auto_watch: bool = True
    cache_version: int = Field(default=2, ge=1)
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    extraction_engine: str = Field(default="markitdown", pattern="^(markitdown|docling)$")
    ignored_dirs: tuple[str, ...] = DEFAULT_IGNORED_DIRS
    priority_folders: tuple[str, ...] = DEFAULT_PRIORITY_FOLDERS

    @property
    def context_dir(self) -> Path:
        """Return the workspace-local runtime directory."""
        return self.root / self.context_dir_name

    @property
    def index_path(self) -> Path:
        """Return the persistent index path."""
        return self.context_dir / "index.json"

    @property
    def config_path(self) -> Path:
        """Return the workspace configuration path."""
        return self.context_dir / "config.toml"

    @property
    def cache_dir(self) -> Path:
        """Return the permanent extraction cache directory."""
        return self.context_dir / "cache"

    @property
    def media_history_dir(self) -> Path:
        """Return the media/document sidecar cache directory."""
        return self.context_dir / "history" / "media"

    @property
    def context_path(self) -> Path:
        """Return the durable human-readable context preservation path."""
        return self.context_dir / "CONTEXT.md"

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
        resolved = Path(root).expanduser().resolve()
        context_dir = resolved / ".contextbox"
        config_path = context_dir / "config.toml"
        if not config_path.exists():
            return cls(root=resolved)
        data = tomllib.loads(config_path.read_text(encoding="utf-8"))
        return cls(root=resolved, **data)


def default_config_toml(config: AppConfig) -> str:
    """Render the default workspace config as TOML.

    Args:
        config: Runtime configuration.

    Returns:
        TOML text.
    """
    ignored = "\n".join(f'  "{item}",' for item in config.ignored_dirs)
    priority = "\n".join(f'  "{item}",' for item in config.priority_folders)
    return f"""# ConTXT BOX workspace configuration.
# Heavy extraction is strict: use exactly one engine, either "markitdown" or "docling".
extraction_engine = "{config.extraction_engine}"
max_inline_bytes = {config.max_inline_bytes}
large_file_bytes = {config.large_file_bytes}
max_neighbors = {config.max_neighbors}
debounce_seconds = {config.debounce_seconds}
auto_watch = {str(config.auto_watch).lower()}

ignored_dirs = [
{ignored}
]

priority_folders = [
{priority}
]
"""
