"""MCP server entry point."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from mcp.server.fastmcp import FastMCP

from contxtbox.config import AppConfig
from contxtbox.mcp.tools import ToolService


def run_server(root: Path | None = None, watch: bool | None = None) -> None:
    """Run the stdio MCP server.

    Args:
        root: Workspace root. Defaults to the current directory.
    """
    service = ToolService(AppConfig.for_root(root or Path.cwd()), watch=watch)
    server = FastMCP("contxtbox")

    @server.tool()
    def server_info() -> dict[str, Any]:
        """Return MCP server process info, including fixed active root."""
        return service.server_info()

    @server.tool()
    def set_root(root: str, index: bool = True) -> dict[str, Any]:
        """Switch the active ConTXT BOX root during this chat."""
        return service.set_root(root, index=index)

    @server.tool()
    def update_index() -> dict[str, Any]:
        """Update the lazy workspace index."""
        return service.update_index()

    @server.tool()
    def health() -> dict[str, Any]:
        """Run ConTXT BOX operational readiness checks."""
        return service.health()

    @server.tool()
    def search(query: str, limit: int = 10) -> list[dict[str, Any]]:
        """Search indexed workspace metadata."""
        return service.search(query, limit)

    @server.tool()
    def get_file(path: str, depth: str = "metadata") -> dict[str, Any]:
        """Return secure file metadata for a workspace path."""
        return service.get_file(path, depth)

    @server.tool()
    def pull_context(task: str, limit: int = 5) -> str:
        """Return a compact context bundle for a task."""
        return service.pull_context(task, limit)

    @server.tool()
    def extract_media(path: str, force: bool = False) -> dict[str, Any]:
        """Extract and permanently cache media context."""
        return service.extract_media(path, force)

    @server.tool()
    def reorganize(instruction: str) -> dict[str, Any]:
        """Preview an intelligent reorganization plan."""
        return service.reorganize(instruction)

    @server.tool()
    def auto_preserve_context(
        summary: str, metadata: dict[str, Any] | None = None
    ) -> dict[str, Any]:
        """Persist high-level chat context."""
        return service.auto_preserve_context(summary, metadata)

    try:
        server.run()
    finally:
        service.close()
