"""MarkItDown-backed document extraction."""

from __future__ import annotations

import contextlib
import io
import warnings
from importlib import import_module
from pathlib import Path
from typing import Any, cast

from contxtbox.media.models import EngineResult


def extract_with_markitdown(path: Path) -> EngineResult:
    """Extract markdown/text content with Microsoft's MarkItDown.

    Args:
        path: File to extract.

    Raises:
        RuntimeError: If MarkItDown is not installed or extraction fails.

    Returns:
        Engine result containing extracted Markdown text and captured warnings.
    """
    captured_stderr = io.StringIO()
    captured_warnings: list[str] = []
    try:
        with (
            warnings.catch_warnings(record=True) as warning_records,
            contextlib.redirect_stderr(captured_stderr),
        ):
            warnings.simplefilter("always")
            module = import_module("markitdown")
            markitdown_cls = cast(Any, module.MarkItDown)
            converter = markitdown_cls()
            result = converter.convert(str(path))
    except ImportError as exc:  # pragma: no cover - exercised when optional dep missing
        msg = "MarkItDown is required for document extraction."
        raise RuntimeError(msg) from exc
    captured_warnings.extend(str(item.message) for item in warning_records)
    text = getattr(result, "text_content", None)
    if not isinstance(text, str):
        msg = f"MarkItDown returned no text for {path}"
        raise RuntimeError(msg)
    warning_lines = [
        line.strip()
        for line in captured_stderr.getvalue().splitlines()
        if line.strip() and any(marker in line.lower() for marker in ("failed", "error", "warning"))
    ]
    all_warnings = [*captured_warnings, *warning_lines]
    status = "partial" if all_warnings else "success"
    return EngineResult(content=text, status=status, warnings=all_warnings[:25])
