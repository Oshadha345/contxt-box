from pathlib import Path

from contxtbox.config import AppConfig
from contxtbox.mcp.tools import ToolService


def test_server_info_reports_fixed_root(tmp_path: Path) -> None:
    service = ToolService(AppConfig.for_root(tmp_path))

    info = service.server_info()

    assert info["name"] == "contxtbox"
    assert info["root"] == str(tmp_path.resolve())
    assert info["root_lifecycle"] == "fixed-at-process-start"
    assert info["restart_required_after_config_change"] is True
    assert info["watcher_enabled"] is False


def test_server_info_reports_watcher_enabled(tmp_path: Path) -> None:
    service = ToolService(AppConfig.for_root(tmp_path), watcher_enabled=True)

    info = service.server_info()

    assert info["watcher_enabled"] is True
