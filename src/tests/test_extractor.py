from pathlib import Path

from contxtbox.config import AppConfig
from contxtbox.core.indexer import Indexer
from contxtbox.media.extractor import MediaExtractor


def test_text_extraction_writes_markdown_sidecar_and_updates_index(tmp_path: Path) -> None:
    source = tmp_path / "notes.md"
    source.write_text("# Notes\n\nImportant context.", encoding="utf-8")
    config = AppConfig.for_root(tmp_path)
    Indexer(config).update()

    result = MediaExtractor(config).extract("notes.md")

    assert result.context_ref.endswith(".context.md")
    assert result.status == "success"
    assert result.duration_seconds >= 0
    sidecar = tmp_path / result.context_ref
    assert sidecar.exists()
    sidecar_text = sidecar.read_text(encoding="utf-8")
    assert "extraction_status: success" in sidecar_text
    assert "Important context." in sidecar_text
    record = Indexer(config).load().files["notes.md"]
    assert record.context_ref == result.context_ref
    assert record.extraction_method == "text-inline"
    assert record.extraction_status == "success"


def test_cached_extraction_preserves_audit_fields(tmp_path: Path) -> None:
    source = tmp_path / "notes.md"
    source.write_text("Cached context.", encoding="utf-8")
    config = AppConfig.for_root(tmp_path)
    Indexer(config).update()
    MediaExtractor(config).extract("notes.md")

    result = MediaExtractor(config).extract("notes.md")

    assert result.status == "success"
    assert result.extractor == "text-inline"
    assert result.metadata["cached"] is True
