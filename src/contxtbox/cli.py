"""Command-line interface for ConTXT BOX."""

from __future__ import annotations

from pathlib import Path
from typing import Annotated, Any

import orjson
import typer

from contxtbox.config import AppConfig
from contxtbox.core.context import ContextPuller
from contxtbox.core.indexer import Indexer
from contxtbox.core.preservation import PreservationStore
from contxtbox.core.reorg import Reorganizer
from contxtbox.mcp.server import run_server
from contxtbox.media.extractor import MediaExtractor
from contxtbox.utils.logging import configure_logging

app = typer.Typer(
    name="contxtbox",
    help="Local-first MCP-compatible persistent knowledge base.",
    no_args_is_help=True,
)


def _config(root: Path | None, verbose: bool) -> AppConfig:
    configure_logging(verbose)
    return AppConfig.for_root(root or Path.cwd())


def _print_json(data: Any) -> None:
    typer.echo(orjson.dumps(data, option=orjson.OPT_INDENT_2).decode("utf-8"))


@app.command()
def init(
    root: Annotated[Path | None, typer.Option(help="Workspace root.")] = None,
    verbose: Annotated[bool, typer.Option("--verbose", "-v")] = False,
) -> None:
    """Initialize the local .contextbox runtime directory."""
    config = _config(root, verbose)
    config.context_dir.mkdir(parents=True, exist_ok=True)
    config.cache_dir.mkdir(parents=True, exist_ok=True)
    typer.echo(f"Initialized {config.context_dir}")


@app.command("index")
def update_index(
    root: Annotated[Path | None, typer.Option(help="Workspace root.")] = None,
    verbose: Annotated[bool, typer.Option("--verbose", "-v")] = False,
) -> None:
    """Update the lazy metadata index."""
    index = Indexer(_config(root, verbose)).update()
    _print_json({"files": len(index.files), "updated_at": index.updated_at.isoformat()})


@app.command("update-index")
def update_index_alias(
    root: Annotated[Path | None, typer.Option(help="Workspace root.")] = None,
    verbose: Annotated[bool, typer.Option("--verbose", "-v")] = False,
) -> None:
    """Alias for `index`."""
    update_index(root, verbose)


@app.command()
def search(
    query: Annotated[str, typer.Argument(help="Search query.")],
    limit: Annotated[int, typer.Option(min=1, max=100)] = 10,
    root: Annotated[Path | None, typer.Option(help="Workspace root.")] = None,
    verbose: Annotated[bool, typer.Option("--verbose", "-v")] = False,
) -> None:
    """Search the workspace index."""
    records = Indexer(_config(root, verbose)).search(query, limit=limit)
    _print_json([record.model_dump(mode="json") for record in records])


@app.command("extract-media")
def extract_media(
    path: Annotated[str, typer.Argument(help="Workspace-relative file path.")],
    force: Annotated[bool, typer.Option(help="Refresh permanent cache.")] = False,
    root: Annotated[Path | None, typer.Option(help="Workspace root.")] = None,
    verbose: Annotated[bool, typer.Option("--verbose", "-v")] = False,
) -> None:
    """Extract and cache file context on demand."""
    result = MediaExtractor(_config(root, verbose)).extract(path, force=force)
    _print_json(result.model_dump(mode="json"))


@app.command("pull-context")
def pull_context(
    task: Annotated[str, typer.Argument(help="Task description.")],
    limit: Annotated[int, typer.Option(min=1, max=20)] = 5,
    root: Annotated[Path | None, typer.Option(help="Workspace root.")] = None,
    verbose: Annotated[bool, typer.Option("--verbose", "-v")] = False,
) -> None:
    """Pull a compact context bundle for a task."""
    typer.echo(ContextPuller(_config(root, verbose)).pull(task, limit=limit))


@app.command()
def preserve(
    summary: Annotated[str, typer.Argument(help="High-level chat summary.")],
    root: Annotated[Path | None, typer.Option(help="Workspace root.")] = None,
    verbose: Annotated[bool, typer.Option("--verbose", "-v")] = False,
) -> None:
    """Persist a compact chat preservation summary."""
    record = PreservationStore(_config(root, verbose)).preserve(summary)
    _print_json(record)


@app.command()
def reorganize(
    instruction: Annotated[str, typer.Argument(help="Reorganization instruction.")],
    root: Annotated[Path | None, typer.Option(help="Workspace root.")] = None,
    verbose: Annotated[bool, typer.Option("--verbose", "-v")] = False,
) -> None:
    """Preview an intelligent reorganization plan without moving files."""
    plan = Reorganizer(_config(root, verbose)).preview(instruction)
    _print_json(plan.model_dump(mode="json"))


@app.command()
def mcp(
    root: Annotated[Path | None, typer.Option(help="Workspace root.")] = None,
    verbose: Annotated[bool, typer.Option("--verbose", "-v")] = False,
) -> None:
    """Start the ConTXT BOX MCP server over stdio."""
    config = _config(root, verbose)
    run_server(config.root)


if __name__ == "__main__":
    app()
