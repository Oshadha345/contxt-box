# Client Verification

Use this checklist before telling users a coding assistant integration is ready.

## Local CLI

```bash
uv run contxtbox --version
uv run contxtbox health --root /path/to/workspace --fail-on-error
uv run contxtbox index --root /path/to/workspace
uv run contxtbox search "test" --root /path/to/workspace
```

## MCP Server Smoke

The server is stdio-based and waits for MCP messages:

```bash
uv run contxtbox mcp --root /path/to/workspace
```

Stop with `Ctrl+C` after confirming it starts without import errors.

## Coding Agent Tool Flow

After connecting the MCP server, ask the agent:

```text
Call contxtbox.health. If status is ok, call update_index, search for "README",
then call pull_context for "understand this workspace".
```

Expected tools:

- `server_info`
- `set_root`
- `health`
- `update_index`
- `search`
- `get_file`
- `pull_context`
- `extract_media`
- `reorganize`
- `auto_preserve_context`

## Acceptance Criteria

- `health.status` is `ok`.
- `server_info.root` matches the expected workspace.
- `set_root` can switch to another explicit workspace when the user asks.
- `update_index` returns a nonzero file count for nonempty folders.
- `search` returns indexed records.
- `get_file(path, depth="metadata")` returns metadata only.
- `get_file(path, depth="full")` writes a sidecar and returns extraction audit fields.
- No user files outside `.contextbox/` are modified.
