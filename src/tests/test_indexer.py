from pathlib import Path

from contxtbox.config import AppConfig
from contxtbox.core.indexer import Indexer


def test_indexer_skips_contextbox(tmp_path: Path) -> None:
    (tmp_path / "README.md").write_text("hello", encoding="utf-8")
    (tmp_path / ".contextbox").mkdir()
    (tmp_path / ".contextbox" / "secret.txt").write_text("skip", encoding="utf-8")

    index = Indexer(AppConfig.for_root(tmp_path)).update()

    assert "README.md" in index.files
    assert ".contextbox/secret.txt" not in index.files


def test_search_matches_path(tmp_path: Path) -> None:
    (tmp_path / "auth.py").write_text("def login(): pass", encoding="utf-8")
    config = AppConfig.for_root(tmp_path)
    Indexer(config).update()

    results = Indexer(config).search("auth")

    assert [record.rel_path for record in results] == ["auth.py"]


def test_indexer_records_neighbors_and_context_summary(tmp_path: Path) -> None:
    docs = tmp_path / "research"
    docs.mkdir()
    (docs / "paper.pdf").write_bytes(b"%PDF")
    (docs / "notes.md").write_text("notes", encoding="utf-8")

    index = Indexer(AppConfig.for_root(tmp_path)).update()
    record = index.files["research/paper.pdf"]

    assert record.filename == "paper.pdf"
    assert record.folder_path == "research"
    assert record.neighbors == ["notes.md"]
    assert "paper.pdf" in record.context_summary
    assert "research" in index.folders
