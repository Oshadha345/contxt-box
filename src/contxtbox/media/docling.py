"""Docling-backed document and image extraction."""

from __future__ import annotations

import contextlib
import io
import warnings
from importlib import import_module
from pathlib import Path
from typing import Any, cast

from contxtbox.media.models import EngineResult


def extract_with_docling(path: Path) -> EngineResult:
    """Extract Markdown content with Docling.

    Args:
        path: File to extract.

    Raises:
        RuntimeError: If Docling is not installed or conversion fails.

    Returns:
        Engine result containing Markdown text and captured warnings.
    """
    captured_stdout = io.StringIO()
    captured_stderr = io.StringIO()
    captured_warnings: list[str] = []
    try:
        with (
            warnings.catch_warnings(record=True) as warning_records,
            contextlib.redirect_stdout(captured_stdout),
            contextlib.redirect_stderr(captured_stderr),
        ):
            warnings.simplefilter("always")
            module = import_module("docling.document_converter")
            converter_cls = cast(Any, module).DocumentConverter
            converter = converter_cls()
            result = converter.convert(str(path))
    except ImportError as exc:  # pragma: no cover - optional runtime dependency
        msg = "Docling is required for Docling extraction. Install with `uv sync --extra media`."
        raise RuntimeError(msg) from exc
    captured_warnings.extend(str(item.message) for item in warning_records)
    document = cast(Any, result).document
    markdown = document.export_to_markdown()
    if not isinstance(markdown, str):
        msg = f"Docling returned no Markdown for {path}"
        raise RuntimeError(msg)
    log_lines = [
        line.strip()
        for line in f"{captured_stdout.getvalue()}\n{captured_stderr.getvalue()}".splitlines()
        if line.strip()
    ]
    warning_lines = [
        line
        for line in log_lines
        if any(marker in line.lower() for marker in ("failed", "error", "warning", "bad_alloc"))
    ]
    all_warnings = [*captured_warnings, *warning_lines]
    status = "partial" if all_warnings else "success"
    return EngineResult(content=markdown, status=status, warnings=all_warnings[:25])
