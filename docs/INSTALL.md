# Installation

ConTXT BOX requires Python 3.12+ and `uv`.

## Windows

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
git clone https://github.com/Oshadha345/contxt-box
cd contxt-box
uv sync --extra media
uv run contxtbox --help
```

## macOS/Linux

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
git clone https://github.com/Oshadha345/contxt-box
cd contxt-box
uv sync --extra media
uv run contxtbox --help
```

## First Workspace

```bash
uv run contxtbox init --root /path/to/workspace
uv run contxtbox health --root /path/to/workspace --fail-on-error
uv run contxtbox index --root /path/to/workspace
```

If you run commands from inside the workspace, `--root` is optional:

```bash
cd /path/to/workspace
uv run contxtbox init
uv run contxtbox health --fail-on-error
uv run contxtbox index
```

On Windows:

```powershell
uv run contxtbox init --root "S:\Papers"
uv run contxtbox health --root "S:\Papers" --fail-on-error
uv run contxtbox index --root "S:\Papers"
```

## Use MarkItDown Or Docling

Default:

```bash
uv run contxtbox extract-media "paper.pdf" --root /path/to/workspace
```

Docling:

```bash
uv run contxtbox extract-media "paper.pdf" --root /path/to/workspace --engine docling --force
```

For stable behavior, edit:

```text
.contextbox/config.toml
```

and set:

```toml
extraction_engine = "docling"
```

## Build From Source

```bash
uv sync --extra dev
uv run ruff check .
uv run black --check .
uv run mypy src/contxtbox
uv run pytest
uv build
```

## Install From PyPI

After the first release is published:

```bash
uv tool install "contxt-box[media]"
contxtbox --help
```
