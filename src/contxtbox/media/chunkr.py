"""Chunkr document extraction adapter."""

from __future__ import annotations

import os
from importlib import import_module
from pathlib import Path
from typing import Any, cast


def extract_with_chunkr(path: Path) -> str:
    """Extract structured document content with Chunkr when configured.

    Chunkr's open-source server is AGPL-3.0 or commercial, while the Python client is MIT.
    ConTXT BOX treats this as an optional external service integration.

    Args:
        path: Document file path.

    Returns:
        Markdown text from Chunkr.
    """
    if not os.environ.get("CHUNKR_API_KEY"):
        msg = "CHUNKR_API_KEY is required for Chunkr extraction."
        raise RuntimeError(msg)
    try:
        module = import_module("chunkr_ai")
    except ImportError as exc:  # pragma: no cover - optional runtime dependency
        msg = "chunkr-ai is required for Chunkr extraction."
        raise RuntimeError(msg) from exc

    chunkr_cls = cast(Any, module.Chunkr)
    client = chunkr_cls()
    task = client.upload(str(path))
    output = task.output()
    markdown = getattr(output, "markdown", None)
    if isinstance(markdown, str):
        return markdown
    return str(output)
