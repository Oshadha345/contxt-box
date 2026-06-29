from pathlib import Path

from contxtbox.config import AppConfig
from contxtbox.mcp.tools import ToolService


def test_server_info_reports_fixed_root(tmp_path: Path) -> None:
    service = ToolService(AppConfig.for_root(tmp_path), watch=False)

    info = service.server_info()

    assert info["name"] == "contxtbox"
    assert info["root"] == str(tmp_path.resolve())
    assert info["root_lifecycle"] == "runtime-switchable-via-set_root"
    assert info["restart_required_after_config_change"] is False
    assert info["watcher_enabled"] is False


def test_server_info_reports_watcher_enabled(tmp_path: Path) -> None:
    service = ToolService(AppConfig.for_root(tmp_path), watch=True)

    info = service.server_info()

    assert info["watcher_enabled"] is True
    service.close()


def test_set_root_switches_active_root(tmp_path: Path) -> None:
    first = tmp_path / "first"
    second = tmp_path / "second"
    first.mkdir()
    second.mkdir()
    service = ToolService(AppConfig.for_root(first), watch=False)

    result = service.set_root(str(second), index=True)

    assert result["server_info"]["root"] == str(second.resolve())
    assert result["health"]["status"] in {"ok", "warn"}
    assert (second / ".contextbox" / "config.toml").exists()
