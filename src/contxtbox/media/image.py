"""Image OCR helpers."""

from __future__ import annotations

from importlib import import_module
from pathlib import Path
from typing import Any, cast


def extract_image_ocr(path: Path) -> str:
    """Extract text from an image with Pillow and Tesseract OCR.

    Args:
        path: Image file path.

    Returns:
        OCR text.
    """
    try:
        pytesseract = import_module("pytesseract")
        image_module = import_module("PIL.Image")
    except ImportError as exc:  # pragma: no cover - optional runtime dependency
        msg = "Pillow and pytesseract are required for OCR extraction."
        raise RuntimeError(msg) from exc

    image_api = cast(Any, image_module)
    ocr_api = cast(Any, pytesseract)
    with image_api.open(path) as image:
        return str(ocr_api.image_to_string(image)).strip()
