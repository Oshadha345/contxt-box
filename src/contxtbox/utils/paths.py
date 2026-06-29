"""Secure path handling helpers."""

from __future__ import annotations

from pathlib import Path

IGNORED_DIRS = {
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
}


def resolve_workspace_path(root: Path, candidate: Path | str) -> Path:
    """Resolve a path and ensure it remains inside the workspace root.

    Args:
        root: Trusted workspace root.
        candidate: User-provided relative or absolute path.

    Raises:
        ValueError: If the path escapes the workspace.

    Returns:
        Resolved absolute path.
    """
    base = root.resolve()
    raw = Path(candidate).expanduser()
    resolved = raw.resolve() if raw.is_absolute() else (base / raw).resolve()
    if resolved != base and base not in resolved.parents:
        msg = f"path escapes workspace: {candidate}"
        raise ValueError(msg)
    return resolved


def relative_to_root(root: Path, path: Path) -> str:
    """Return a POSIX-style path relative to root."""
    return path.resolve().relative_to(root.resolve()).as_posix()


def should_skip(path: Path, root: Path, context_dir_name: str = ".contextbox") -> bool:
    """Return whether a path should be ignored during indexing."""
    try:
        rel_parts = path.resolve().relative_to(root.resolve()).parts
    except ValueError:
        return True
    return any(part in IGNORED_DIRS or part == context_dir_name for part in rel_parts)
