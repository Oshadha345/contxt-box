# MCP Client Setup

ConTXT BOX runs as an MCP stdio server. If `--root` is omitted, it uses the
MCP process current working directory as the context root.

Root behavior:

- If `--root` is omitted, ConTXT BOX uses the MCP process current working directory.
- If a user asks to switch roots during a chat, call `set_root(path)`.
- `set_root(path)` initializes `.contextbox`, updates the index, and restarts the watcher for that root.

Recommended Codex setup: use a project-scoped `.codex/config.toml` and omit
`--root`. Then each project naturally uses its own folder as the ConTXT root.

## Command

```powershell
uv run --directory M:\contxt-box contxtbox mcp --root S:\Papers
```

Published package, current-directory root:

```powershell
uvx --from "contxt-box[media]" contxtbox mcp
```

## JSON Config Shape

```json
{
  "mcpServers": {
    "contxtbox": {
      "command": "uv",
      "args": [
        "run",
        "--directory",
        "M:\\contxt-box",
        "contxtbox",
        "mcp",
        "--root",
        "S:\\Papers"
      ]
    }
  }
}
```

## TOML Config Shape

Project-scoped `.codex/config.toml` recommended:

```toml
[mcp_servers.contxtbox]
command = "uvx"
args = [
  "--from",
  "contxt-box[media]",
  "contxtbox",
  "mcp",
]
startup_timeout_sec = 60
tool_timeout_sec = 300
enabled = true
```

Global config with explicit root:

```toml
[mcp_servers.contxtbox]
command = "uv"
args = [
  "run",
  "--directory",
  "M:\\contxt-box",
  "contxtbox",
  "mcp",
  "--root",
  "S:\\Papers",
]
```

## Agent Startup Prompt

```text
Use the contxtbox MCP server. First call health. If status is ok, call update_index,
then search and pull_context before reading individual files. Use get_file with
depth="full" only when full document/image context is needed.
```

Better first prompt:

```text
Use contxtbox. First call server_info. If I did not specify a context root,
use the current root. If I give a different root later, call set_root with that
path, then health and update_index.
```

## Root Changes

For stdio MCP servers, Codex starts the server as a child process. If `--root`
is omitted, ConTXT BOX uses the process current working directory. If `--root`
is provided, it starts with that path:

```toml
[mcp_servers.contxtbox]
command = "uvx"
args = [
  "--from",
  "contxt-box[media]",
  "contxtbox",
  "mcp",
  "--root",
  "M:\\FYP",
]
```

To switch during a chat, ask the agent to call:

```text
set_root("M:\\FYP")
```

Use:

```text
/mcp
```

to inspect MCP servers. The `server_info` and `health` tools both report the
active root.

## Watch Mode

The MCP server starts a background watchdog by default for the active root. The
initial index is updated at MCP startup and after `set_root`, then filesystem
changes are debounced and re-indexed. Disable this per workspace in
`.contextbox/config.toml`:

```toml
auto_watch = false
```

or for a single MCP launch:

```powershell
contxtbox mcp --no-watch
```
