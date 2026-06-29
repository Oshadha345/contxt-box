# Claude Code Notes

Use ConTXT BOX through the MCP server or CLI.

```bash
uv run contxtbox init
uv run contxtbox health
uv run contxtbox index
uv run contxtbox mcp
```

Behavior should stay minimal and structured: inspect the index first, pull only task-relevant
context, and preserve durable summaries before long-running context is lost.
