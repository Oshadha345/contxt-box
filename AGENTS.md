# AGENTS.md

ConTXT BOX agents work in a Ponytail plus gstack style: strict, minimal, scoped, and structured. Prefer small, verifiable changes over broad rewrites.

## Operating Rules

- Inspect `git status --short` before edits.
- Do not revert user or peer-agent changes.
- Keep implementation and documentation claims aligned.
- Use full type hints, Google-style docstrings, structured logging, and secure path handling.
- Keep heavy media integrations lazy imported so the CLI remains fast.
- Preserve attribution links when mentioning upstream tools.

## Architecture

- CLI entry: `src/contxtbox/cli.py`
- Config: `src/contxtbox/config.py`
- Core: `src/contxtbox/core/`
- MCP tools/server: `src/contxtbox/mcp/`
- Media adapters: `src/contxtbox/media/`
- Storage helpers: `src/contxtbox/storage/`
- Path/logging utilities: `src/contxtbox/utils/`
- Tests: `src/tests/`

## Pipeline Contract

1. Index cheaply first.
2. Extract lazily on demand.
3. Cache permanent extraction results.
4. Preserve high-level chat context as structured JSONL.
5. Reorganize only through previews until an explicit apply flow exists.
6. Return concise MCP results suitable for agent context windows.

## External Tools

- MarkItDown is the broad document fallback.
- Chunkr is optional and requires `CHUNKR_API_KEY`; respect AGPL/commercial server licensing.
- faster-whisper handles local transcription.
- FFmpeg is an external binary dependency; `ffmpeg-python` is only a wrapper.
- Pillow and pytesseract provide offline OCR.
- sentence-transformers and ChromaDB are planned for semantic retrieval.
- watchdog is planned for watch-mode indexing.

## Verification

Run:

```bash
uv sync
uv sync --extra dev
uv sync --extra all
uv run contxtbox --help
uv run pytest
uv run ruff check .
uv run black --check .
uv run mypy src/contxtbox
```
