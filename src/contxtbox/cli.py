"""Command-line interface for ConTXT BOX."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Annotated, Any

import orjson
import typer

from contxtbox import __version__
from contxtbox.config import AppConfig, default_config_toml
from contxtbox.core.context import ContextPuller
from contxtbox.core.health import HealthChecker
from contxtbox.core.indexer import Indexer
from contxtbox.core.preservation import PreservationStore
from contxtbox.core.reorg import Reorganizer
from contxtbox.core.watcher import watch_workspace
from contxtbox.mcp.server import run_server
from contxtbox.media.extractor import MediaExtractor
from contxtbox.utils.logging import configure_logging

app = typer.Typer(
    name="contxtbox",
    help="Local-first MCP-compatible persistent knowledge base.",
    no_args_is_help=True,
)


def _version_callback(value: bool) -> None:
    if value:
        typer.echo(f"contxtbox {__version__}")
        raise typer.Exit


@app.callback()
def main(
    version: Annotated[
        bool | None,
        typer.Option("--version", callback=_version_callback, is_eager=True),
    ] = None,
) -> None:
    """Run ConTXT BOX."""


def _config(root: Path | None, verbose: bool) -> AppConfig:
    configure_logging(verbose)
    return AppConfig.for_root(root or Path.cwd())


def _print_json(data: Any) -> None:
    sys.stdout.buffer.write(orjson.dumps(data, option=orjson.OPT_INDENT_2))
    sys.stdout.buffer.write(b"\n")


def _print_text(data: str) -> None:
    sys.stdout.buffer.write(data.encode("utf-8", errors="replace"))
    sys.stdout.buffer.write(b"\n")


@app.command()
def init(
    root: Annotated[Path | None, typer.Option(help="Workspace root.")] = None,
    verbose: Annotated[bool, typer.Option("--verbose", "-v")] = False,
) -> None:
    """Initialize the local .contextbox runtime directory."""
    config = _config(root, verbose)
    config.context_dir.mkdir(parents=True, exist_ok=True)
    config.cache_dir.mkdir(parents=True, exist_ok=True)
    config.media_history_dir.mkdir(parents=True, exist_ok=True)
    if not config.config_path.exists():
        config.config_path.write_text(default_config_toml(config), encoding="utf-8")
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
    engine: Annotated[
        str | None,
        typer.Option(help="Strict extraction engine: markitdown or docling."),
    ] = None,
    root: Annotated[Path | None, typer.Option(help="Workspace root.")] = None,
    verbose: Annotated[bool, typer.Option("--verbose", "-v")] = False,
) -> None:
    """Extract and cache file context on demand."""
    config = _config(root, verbose)
    if engine is not None:
        config = config.model_copy(update={"extraction_engine": engine})
    result = MediaExtractor(config).extract(path, force=force)
    _print_json(result.model_dump(mode="json"))


@app.command("pull-context")
def pull_context(
    task: Annotated[str, typer.Argument(help="Task description.")],
    limit: Annotated[int, typer.Option(min=1, max=20)] = 5,
    root: Annotated[Path | None, typer.Option(help="Workspace root.")] = None,
    verbose: Annotated[bool, typer.Option("--verbose", "-v")] = False,
) -> None:
    """Pull a compact context bundle for a task."""
    _print_text(ContextPuller(_config(root, verbose)).pull(task, limit=limit))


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
def health(
    root: Annotated[Path | None, typer.Option(help="Workspace root.")] = None,
    fail_on_error: Annotated[
        bool,
        typer.Option(help="Exit with code 1 when health status is fail."),
    ] = False,
    verbose: Annotated[bool, typer.Option("--verbose", "-v")] = False,
) -> None:
    """Run production readiness checks."""
    report = HealthChecker(_config(root, verbose)).run()
    _print_json(report)
    if fail_on_error and report["status"] == "fail":
        raise typer.Exit(code=1)


@app.command("config-show")
def config_show(
    root: Annotated[Path | None, typer.Option(help="Workspace root.")] = None,
    verbose: Annotated[bool, typer.Option("--verbose", "-v")] = False,
) -> None:
    """Print the effective workspace configuration."""
    config = _config(root, verbose)
    _print_json(config.model_dump(mode="json"))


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
def watch(
    root: Annotated[Path | None, typer.Option(help="Workspace root.")] = None,
    debounce_seconds: Annotated[float | None, typer.Option(min=0.5, max=60.0)] = None,
    verbose: Annotated[bool, typer.Option("--verbose", "-v")] = False,
) -> None:
    """Watch the workspace and update the index after file changes."""
    config = _config(root, verbose)
    Indexer(config).update()
    watch_workspace(config, debounce_seconds=debounce_seconds or config.debounce_seconds)


@app.command()
def mcp(
    root: Annotated[Path | None, typer.Option(help="Workspace root.")] = None,
    watch: Annotated[
        bool | None,
        typer.Option(help="Start background watchdog indexing for the active root."),
    ] = None,
    verbose: Annotated[bool, typer.Option("--verbose", "-v")] = False,
) -> None:
    """Start the ConTXT BOX MCP server over stdio."""
    config = _config(root, verbose)
    run_server(config.root, watch=watch)


if __name__ == "__main__":
    app()
