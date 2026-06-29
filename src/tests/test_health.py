from pathlib import Path

from contxtbox.config import AppConfig
from contxtbox.core.health import HealthChecker
from contxtbox.core.indexer import Indexer


def test_health_reports_missing_index_as_warning(tmp_path: Path) -> None:
    report = HealthChecker(AppConfig.for_root(tmp_path)).run()

    assert report["status"] in {"ok", "warn"}
    assert report["index"]["exists"] is False
    checks = {check["name"]: check for check in report["checks"]}
    assert checks["index_schema"]["severity"] == "warning"


def test_health_reports_index_summary(tmp_path: Path) -> None:
    (tmp_path / "notes.md").write_text("notes", encoding="utf-8")
    config = AppConfig.for_root(tmp_path)
    Indexer(config).update()

    report = HealthChecker(config).run()

    assert report["index"]["exists"] is True
    assert report["index"]["files"] == 1
    assert report["index"]["version"] == config.cache_version
