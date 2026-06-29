# Production Readiness

This is the standard local production flow for ConTXT BOX.

```powershell
uv sync --extra media
uv run contxtbox init --root "S:\Papers"
uv run contxtbox config-show --root "S:\Papers"
uv run contxtbox health --root "S:\Papers" --fail-on-error
uv run contxtbox index --root "S:\Papers"
uv run contxtbox watch --root "S:\Papers"
```

For Codex MCP, prefer project-scoped `.codex/config.toml` and omit `--root`.
ConTXT BOX then uses the Codex project working directory as the context root.

## Required Checks

Before connecting a coding assistant, `health` should report `status: ok`.

The health command verifies:

- root readability,
- `.contextbox` presence and writability,
- `config.toml`,
- MCP import,
- watchdog import,
- MarkItDown and Docling availability,
- index schema,
- extraction status summary.

## Workspace Config

Edit `.contextbox/config.toml` to choose stable behavior per workspace.

```toml
extraction_engine = "markitdown"
max_inline_bytes = 512000
large_file_bytes = 50000000
max_neighbors = 10
debounce_seconds = 2.0
auto_watch = true
```

Use `docling` when layout quality is more important than speed.

## Operating Policy

- Run `index` before first agent use.
- Run `watch` during active work.
- Use `extract-media` only for files that need full context.
- Treat `partial` extraction status as usable but review warnings.
- Keep `.contextbox/` local unless intentionally sharing context artifacts.

## Public Release

For PyPI publishing, ConTXT BOX uses PyPI Trusted Publishing through GitHub Actions.

Before pushing a tag, configure a PyPI Trusted Publisher:

- PyPI project: `contxt-box`
- Owner: `Oshadha345`
- Repository: `contxt-box`
- Workflow: `publish-pypi.yml`
- Environment: `pypi`

Then publish by pushing a version tag:

```bash
git tag v0.1.0
git push origin v0.1.0
```
