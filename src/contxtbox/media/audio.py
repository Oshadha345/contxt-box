"""Audio transcription helpers."""

from __future__ import annotations

from importlib import import_module
from pathlib import Path
from typing import Any, cast


def transcribe_audio(path: Path, model_name: str = "base") -> str:
    """Transcribe an audio file with faster-whisper.

    Args:
        path: Audio file path.
        model_name: faster-whisper model name.

    Returns:
        Timestamped transcript.
    """
    try:
        module = import_module("faster_whisper")
    except ImportError as exc:  # pragma: no cover - optional runtime dependency
        msg = "faster-whisper is required for local transcription."
        raise RuntimeError(msg) from exc

    whisper_model = cast(Any, module.WhisperModel)
    model = whisper_model(model_name, device="cpu", compute_type="int8")
    segments, _info = model.transcribe(str(path), vad_filter=True)
    lines = [
        f"[{segment.start:.2f}-{segment.end:.2f}] {segment.text.strip()}" for segment in segments
    ]
    return "\n".join(lines).strip()
