"""MarkItDown-backed document extraction."""

from __future__ import annotations

from importlib import import_module
from pathlib import Path
from typing import Any, cast


def extract_with_markitdown(path: Path) -> str:
    """Extract markdown/text content with Microsoft's MarkItDown.

    Args:
        path: File to extract.

    Raises:
        RuntimeError: If MarkItDown is not installed or extraction fails.

    Returns:
        Extracted markdown text.
    """
    try:
        module = import_module("markitdown")
    except ImportError as exc:  # pragma: no cover - exercised when optional dep missing
        msg = "MarkItDown is required for document extraction."
        raise RuntimeError(msg) from exc

    markitdown_cls = cast(Any, module.MarkItDown)
    converter = markitdown_cls()
    result = converter.convert(str(path))
    text = getattr(result, "text_content", None)
    if not isinstance(text, str):
        msg = f"MarkItDown returned no text for {path}"
        raise RuntimeError(msg)
    return text
