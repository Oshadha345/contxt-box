# AGENTS.md

ConTXT BOX agents follow a strict Ponytail plus gstack style: minimal, structured, scoped, and reliable. The product goal is an external context box that connects any local folder to coding assistants through CLI and MCP.

## Non-Negotiable Scope

- Core heavy extraction has exactly two supported engines: MarkItDown and Docling.
- Do not add fallback chains across OCR, audio, video, Whisper, FFmpeg, Chunkr, or vision APIs unless the product scope is explicitly changed.
- Indexing must stay lazy. Do not open or parse heavy documents/images during `index` or watchdog updates.
- Heavy extraction happens only through `extract-media` or MCP `get_file(path, depth="full")`.
- Never overwrite user files. Store generated context only under `.contextbox/`.

## Index Contract

Every indexed file must include:

- `rel_path`
- `filename`
- `folder_path`
- `mtime`
- `size`
- `file_type`
- `neighbors`
- `parent_folder_summary`
- `last_indexed`
- `context_summary`

Cheap `context_summary` must be based on filename, folder, and neighbors only. It should be 1-2 concise sentences and avoid wild speculation.

## Configuration Contract

- `init` must create `.contextbox/config.toml` if it is missing.
- Runtime behavior must load `.contextbox/config.toml` through `AppConfig.for_root`.
- Configurable settings include extraction engine, ignore directories, priority folders,
  max neighbors, inline byte limit, large file limit, watchdog debounce, and auto-watch.
- Do not add hidden behavior that bypasses the workspace config.

## Folder And Neighbor Rules

- Every folder gets a lightweight summary based on its name and top-level files.
- Every file records up to 10 sibling files.
- File summaries should use 5-7 nearby files as context cues.
- Prioritize special folders in indexing order: `codebases/`, `research/`, `specs/`, `decisions/`, `assets/images/`.

## Extraction Contract

- Cache sidecars at `.contextbox/history/media/<sanitized_path>.context.md`.
- After extraction, update `index.json` with `extracted_at`, `context_ref`,
  `extraction_method`, `extraction_status`, `extraction_warnings`, and
  `extraction_duration_seconds`.
- Capture engine warnings and noisy stdout/stderr as structured audit metadata.
- Large files over 50 MB get metadata-only sidecars unless explicit chunked extraction is implemented later.
- The configured engine is strict. If Docling is selected and fails, report the failure. Do not silently switch to MarkItDown.

## Watchdog Contract

- `watch` uses watchdog to debounce filesystem changes.
- MCP starts a non-blocking watchdog for the active root by default when `auto_watch = true`.
- MCP root changes during a chat must use `set_root(path)` and then `health`.
- Watch updates must call the same incremental indexer as `update_index`.
- Ignore `.git/`, `.contextbox/`, virtual environments, caches, and dependency folders.

## Preservation Contract

- Preserve high-level chat context into `.contextbox/CONTEXT.md`.
- Also append structured records to `.contextbox/preservation.jsonl`.
- Capture decisions, open items, progress, and file/media references.

## Verification

```bash
uv sync
uv sync --extra media
uv run contxtbox --help
uv run contxtbox health --root .
uv run contxtbox config-show --root .
uv run pytest
uv run ruff check .
uv run black --check .
uv run mypy src/contxtbox
```
