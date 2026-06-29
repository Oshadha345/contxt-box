# MCP Client Setup

ConTXT BOX runs as an MCP stdio server.

Important lifecycle rule: the active `--root` is fixed when the MCP process
starts. If you change Codex `config.toml`, restart the Codex session or MCP
server before expecting the new root to apply.

## Command

```powershell
uv run --directory M:\contxt-box contxtbox mcp --root S:\Papers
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

## Root Changes

For stdio MCP servers, Codex starts the server as a child process. ConTXT BOX
loads `--root` at process startup:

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

If this value changes from `S:\Papers` to `M:\FYP`, the already-running server
will still report `S:\Papers` until Codex restarts the MCP server. Use:

```text
/mcp
```

to inspect the active server, then restart the Codex session after config
changes. The `server_info` and `health` tools both report the active root.
