<div align="center">
  <img src="./logo/logo.svg" alt="ConTXT BOX" width="720">

  <h1>ConTXT BOX</h1>

  <p><strong>Local-first persistent context for long-running AI work.</strong></p>

  <p>
    <a href="https://github.com/Oshadha345/contxt-box/actions"><img alt="CI" src="https://img.shields.io/github/actions/workflow/status/Oshadha345/contxt-box/ci.yml?style=flat-square"></a>
    <a href="https://pypi.org/project/contxt-box/"><img alt="Python" src="https://img.shields.io/badge/python-3.12%2B-3776AB?style=flat-square&logo=python&logoColor=white"></a>
    <a href="https://github.com/modelcontextprotocol/python-sdk"><img alt="MCP" src="https://img.shields.io/badge/MCP-ready-111827?style=flat-square"></a>
    <a href="https://github.com/microsoft/markitdown"><img alt="MarkItDown" src="https://img.shields.io/badge/MarkItDown-integrated-2563EB?style=flat-square"></a>
    <a href="https://github.com/lumina-ai-inc/chunkr"><img alt="Chunkr" src="https://img.shields.io/badge/Chunkr-optional-7C3AED?style=flat-square"></a>
    <a href="https://github.com/openai/whisper"><img alt="Whisper" src="https://img.shields.io/badge/Whisper-transcription-059669?style=flat-square"></a>
    <a href="https://ffmpeg.org/"><img alt="FFmpeg" src="https://img.shields.io/badge/FFmpeg-media-DC2626?style=flat-square"></a>
    <a href="./LICENSE"><img alt="License" src="https://img.shields.io/badge/license-MIT-black?style=flat-square"></a>
  </p>

  <p>
    <a href="#what-is-it">What is it?</a> /
    <a href="#features">Features</a> /
    <a href="#quick-start">Quick Start</a> /
    <a href="#how-it-works">How It Works</a> /
    <a href="#mcp-tools">MCP Tools</a> /
    <a href="#roadmap">Roadmap</a>
  </p>
</div>

---

## What Is It?

ConTXT BOX turns a local folder into an MCP-compatible knowledge base for AI agents. It builds a cheap file index first, extracts expensive context only when requested, caches every extraction permanently, and preserves high-level chat state before useful decisions disappear from the active conversation.

The package name is `contxtbox`; the distribution and alternate CLI command are `contxt-box`.

## Features

- Local-first `.contextbox/` memory layer with Git-friendly defaults.
- Lazy metadata indexing for codebases, documents, images, audio, and video.
- On-demand extraction through [MarkItDown](https://github.com/microsoft/markitdown), optional [Chunkr](https://github.com/lumina-ai-inc/chunkr), [Tesseract OCR](https://github.com/tesseract-ocr/tesseract), [faster-whisper](https://github.com/SYSTRAN/faster-whisper), and [FFmpeg](https://ffmpeg.org/).
- Permanent JSON cache keyed by workspace-relative paths.
- MCP tools for Claude Code, Cursor, and other MCP clients.
- Preview-only reorganization plans before any file movement.
- Ponytail and gstack inspired agent rules: minimal, structured, scoped, and easy to review.

## Quick Start

```bash
uv sync
uv run contxtbox --help
uv run contxtbox init
uv run contxtbox index
uv run contxtbox search "authentication flow"
uv run contxtbox pull-context "continue login feature"
uv run contxtbox mcp
```

The command `uv run contxt-box --help` is also installed.

Install the full media/vector stack when you need OCR, transcription, video processing, embeddings, or watch mode:

```bash
uv sync --extra all
```

## How It Works

```text
workspace/
|-- source files, docs, media
`-- .contextbox/
    |-- index.json          lazy metadata index
    |-- cache/              permanent extraction results
    `-- preservation.jsonl  compact chat summaries
```

### Pipeline

1. `init` creates the local runtime directory.
2. `index` scans file metadata, hashes content, classifies media type, and skips `.git`, `.venv`, `node_modules`, and `.contextbox`.
3. `search` performs fast metadata search without opening heavy files.
4. `extract-media` resolves paths securely inside the workspace, then selects a lazy extractor:
   - text/code: direct UTF-8 read for small files,
   - PDF/documents: Chunkr when `CHUNKR_API_KEY` is set, otherwise MarkItDown,
   - images: Pillow plus pytesseract OCR, with MarkItDown fallback,
   - audio: faster-whisper,
   - video: FFmpeg audio normalization plus faster-whisper.
5. `pull-context` searches, extracts only matching files, and emits compact context blocks.
6. `preserve` appends durable chat summaries to JSONL.
7. `reorganize` returns a deterministic preview plan. It does not move files.

## MCP Tools

The MCP server exposes:

- `update_index()`
- `search(query, limit=10)`
- `get_file(path, depth=0)`
- `pull_context(task, limit=5)`
- `extract_media(path, force=false)`
- `reorganize(instruction)`
- `auto_preserve_context(summary, metadata=null)`

Start it with:

```bash
uv run contxtbox mcp
```

## Attribution

ConTXT BOX integrates with or is inspired by these projects:

- [Model Context Protocol Python SDK](https://github.com/modelcontextprotocol/python-sdk), MIT.
- [MarkItDown](https://github.com/microsoft/markitdown), MIT.
- [Chunkr](https://github.com/lumina-ai-inc/chunkr), AGPL-3.0 or commercial for the server; [`chunkr-ai`](https://pypi.org/project/chunkr-ai/) Python client is MIT.
- [faster-whisper](https://github.com/SYSTRAN/faster-whisper), MIT, and [OpenAI Whisper](https://github.com/openai/whisper), MIT.
- [ffmpeg-python](https://github.com/kkroening/ffmpeg-python), Apache-2.0, and [FFmpeg](https://www.ffmpeg.org/legal.html), LGPL/GPL depending on build flags.
- [Pillow](https://github.com/python-pillow/Pillow), PIL-style license.
- [pytesseract](https://github.com/madmaze/pytesseract) and [Tesseract OCR](https://github.com/tesseract-ocr/tesseract), Apache-2.0.
- [sentence-transformers](https://github.com/huggingface/sentence-transformers), Apache-2.0 library with model-specific licenses.
- [ChromaDB](https://github.com/chroma-core/chroma), Apache-2.0.
- [watchdog](https://github.com/gorakhargosh/watchdog), Apache-2.0.
- [gstack](https://github.com/garrytan/gstack), MIT, as developer workflow inspiration.
- [Ponytail](https://github.com/DietrichGebert/ponytail), MIT, as minimal agent behavior inspiration.

## Roadmap

- Strict CLI and MCP contracts.
- Watch mode with watchdog debounce.
- ChromaDB-backed semantic retrieval.
- Rich Chunkr layout chunks with bounding boxes.
- Safe apply/undo flow for reorganization.
- First-class agent chat preservation triggers.

## License

MIT. See [LICENSE](./LICENSE).
