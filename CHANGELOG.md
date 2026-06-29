# Changelog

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
