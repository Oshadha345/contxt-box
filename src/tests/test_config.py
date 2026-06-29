from pathlib import Path

from contxtbox.config import AppConfig, default_config_toml
from contxtbox.core.indexer import Indexer

MAX_INLINE_BYTES = 128
LARGE_FILE_BYTES = 1024
MAX_NEIGHBORS = 2
DEBOUNCE_SECONDS = 3.5


def test_config_loads_workspace_toml(tmp_path: Path) -> None:
    context = tmp_path / ".contextbox"
    context.mkdir()
    (context / "config.toml").write_text(
        """
extraction_engine = "docling"
max_inline_bytes = 128
large_file_bytes = 1024
max_neighbors = 2
debounce_seconds = 3.5
auto_watch = false
ignored_dirs = ["skipme"]
priority_folders = ["research/"]
""".strip(),
        encoding="utf-8",
    )

    config = AppConfig.for_root(tmp_path)

    assert config.extraction_engine == "docling"
    assert config.max_inline_bytes == MAX_INLINE_BYTES
    assert config.large_file_bytes == LARGE_FILE_BYTES
    assert config.max_neighbors == MAX_NEIGHBORS
    assert config.debounce_seconds == DEBOUNCE_SECONDS
    assert config.auto_watch is False
    assert config.ignored_dirs == ("skipme",)
    assert config.priority_folders == ("research/",)


def test_default_config_toml_round_trips(tmp_path: Path) -> None:
    config = AppConfig.for_root(tmp_path)
    context = tmp_path / ".contextbox"
    context.mkdir()
    (context / "config.toml").write_text(default_config_toml(config), encoding="utf-8")

    loaded = AppConfig.for_root(tmp_path)

    assert loaded.extraction_engine == config.extraction_engine
    assert loaded.ignored_dirs == config.ignored_dirs


def test_configured_ignored_dirs_are_not_indexed(tmp_path: Path) -> None:
    context = tmp_path / ".contextbox"
    context.mkdir()
    (context / "config.toml").write_text(
        'ignored_dirs = ["skipme"]\npriority_folders = []\n',
        encoding="utf-8",
    )
    (tmp_path / "keep.md").write_text("keep", encoding="utf-8")
    ignored = tmp_path / "skipme"
    ignored.mkdir()
    (ignored / "drop.md").write_text("drop", encoding="utf-8")

    index = Indexer(AppConfig.for_root(tmp_path)).update()

    assert "keep.md" in index.files
    assert "skipme/drop.md" not in index.files
