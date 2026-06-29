# Contributing

ConTXT BOX is built as a local-first, security-conscious Python package.

## Development

```bash
uv sync --extra dev
uv run pytest
uv run ruff check .
uv run black --check .
uv run mypy src/contxtbox
uv build
```

## Standards

- Use Python 3.12+ and full type hints.
- Keep heavy integrations lazy imported.
- Prefer secure path resolution through `contxtbox.utils.paths`.
- Add tests for user-facing CLI, indexing, storage, and MCP tool behavior.
- Attribute upstream tools when adding integrations.
