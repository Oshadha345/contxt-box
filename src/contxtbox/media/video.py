"""Video extraction helpers."""

from __future__ import annotations

import tempfile
from importlib import import_module
from pathlib import Path
from typing import Any, cast

from contxtbox.media.audio import transcribe_audio


def transcribe_video(path: Path, model_name: str = "base") -> str:
    """Extract audio from a video and transcribe it.

    Args:
        path: Video file path.
        model_name: faster-whisper model name.

    Returns:
        Timestamped transcript.
    """
    try:
        ffmpeg = import_module("ffmpeg")
    except ImportError as exc:  # pragma: no cover - optional runtime dependency
        msg = "ffmpeg-python is required for video audio extraction."
        raise RuntimeError(msg) from exc

    ffmpeg_api = cast(Any, ffmpeg)
    with tempfile.TemporaryDirectory(prefix="contxtbox-") as temp_dir:
        audio_path = Path(temp_dir) / "audio.wav"
        (
            ffmpeg_api.input(str(path))
            .output(str(audio_path), ac=1, ar="16000", format="wav", loglevel="error")
            .overwrite_output()
            .run(capture_stdout=True, capture_stderr=True)
        )
        return transcribe_audio(audio_path, model_name=model_name)
