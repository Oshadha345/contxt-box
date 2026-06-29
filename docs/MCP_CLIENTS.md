# MCP Client Setup

ConTXT BOX runs as an MCP stdio server.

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
