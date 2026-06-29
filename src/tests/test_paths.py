from pathlib import Path

import pytest

from contxtbox.utils.paths import resolve_workspace_path


def test_resolve_workspace_path_blocks_escape(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="escapes workspace"):
        resolve_workspace_path(tmp_path, "../outside.txt")
