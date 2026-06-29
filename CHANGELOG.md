# Changelog

## 0.1.3

- Add MCP `set_root(path)` for runtime context-root switching during a chat.
- `set_root` initializes `.contextbox`, updates the index, and restarts the watcher.
- Update MCP docs to prefer asking for a root once, with current working directory fallback.

## 0.1.2

- MCP now supports the intuitive current-working-directory root path when `--root` is omitted.
- MCP starts a background watchdog by default for the active root when `auto_watch = true`.
- Document project-scoped Codex MCP config as the recommended setup.

## 0.1.1

- Add MCP `server_info()` tool to report the active fixed root and restart requirement.
- Document that Codex/MCP stdio servers must be restarted after changing `--root`.

## 0.1.0

- Strict local-first indexing with folder summaries, neighbor cues, and cheap file summaries.
- On-demand document/image extraction through one configured engine: MarkItDown or Docling.
- Markdown sidecar cache under `.contextbox/history/media/`.
- Extraction audit metadata: status, warnings, duration, method, and sidecar reference.
- MCP server tools for health, indexing, search, file access, extraction, reorganization, and preservation.
- Watchdog-based watch mode.
- Workspace config in `.contextbox/config.toml`.
- Production health checks and CI workflow.
