<div align="center">
  <img src="./logo/logo.svg" alt="ConTXT BOX" width="720" height="auto">

  <h1>ConTXT BOX</h1>
  
  <p><strong>The AI-powered persistent knowledge base for long-running projects.</strong></p>

  <p>
    Turn any local folder into an intelligent, self-organizing memory layer that seamlessly integrates with Claude Code, Cursor, and other AI agents.
  </p>

  <p>
    <a href="https://github.com/Oshadha345/contxt-box/actions"><img src="https://img.shields.io/github/actions/workflow/status/Oshadha345/contxt-box/ci.yml?style=flat-square&color=00F0FF" alt="CI"></a>
    <a href="https://github.com/Oshadha345/contxt-box/releases"><img src="https://img.shields.io/github/v/release/Oshadha345/contxt-box?style=flat-square&color=FF007A" alt="Release"></a>
    <a href="https://github.com/Oshadha345/contxt-box/blob/main/LICENSE"><img src="https://img.shields.io/github/license/Oshadha345/contxt-box?style=flat-square&color=5B21B6" alt="MIT"></a>
    <img src="https://img.shields.io/badge/Python-3.12+-blue?style=flat-square&logo=python" alt="Python">
    <img src="https://img.shields.io/badge/MCP-Ready-00F0FF?style=flat-square" alt="MCP">
  </p>

  <p>
    <a href="#features">Features</a> • 
    <a href="#quick-start">Quick Start</a> • 
    <a href="#how-it-works">How It Works</a> • 
    <a href="#mcp-tools">MCP Tools</a> • 
    <a href="#roadmap">Roadmap</a>
  </p>
</div>

---

## What is ConTXT BOX?

**ConTXT BOX** is a local-first, MCP-native persistent knowledge base that solves context loss in long-running AI projects.

It intelligently indexes your folder (documents, codebases, images, audio, video), extracts high-quality context on demand, auto-preserves chat sessions, and provides clean, structured memory that your AI agents can directly use.

## ✨ Features

- **Multi-Modal Support** — Documents, PDFs, images, audio, video, and full codebases with smart extraction (MarkItDown, Chunkr, Vision, Whisper, FFmpeg).
- **Lazy + Intelligent Indexing** — Cheap metadata by default. Full OCR, transcription, or vision only when needed — results cached permanently.
- **Automatic Chat Preservation** — High-level context extraction when sessions near token limits.
- **Smart Reorganization** — AI-powered folder suggestions with safe previews and undo.
- **MCP-First Design** — Native integration with Claude Code, Cursor, and other agents.
- **Token-Efficient** — Ponytail-inspired strict rules and structured outputs.
- **Private & Local** — Everything runs on your machine. Full Git compatibility.

## 🚀 Quick Start

### 1. Installation

```bash
# Recommended: uv
uv tool install contxt-box

# or pip
pip install contxt-box
```

### 2. Initialize in your project

```bash
cd /path/to/your-awesome-project
contxt-box init
```

### 3. Index files

```bash
contxt-box update-index
```

### 4. Use with your AI agents

```bash
# Search
contxt-box search "authentication flow"

# Pull clean context
contxt-box pull-context "continue login feature"

# Start MCP server
contxt-box mcp --start
```

## 📖 How It Works

ConTXT BOX augments your project folder with a lightweight `.contextbox/` layer while keeping everything human-readable.

- **Indexing** → Automatic detection of changes with smart metadata.
- **Extraction** → Tiered processing (cheap → full vision/transcription).
- **Memory** → Auto chat summaries + cached media contexts.
- **Retrieval** → Fast search + clean context blocks for agents.

## 🛠️ MCP Tools

Your AI agents can directly call:

- `update_index`
- `search(query)`
- `get_file(path, depth)`
- `pull_context(task)`
- `extract_media(path, force)`
- `reorganize(instruction)`
- `auto_preserve_context()`

## 📸 Screenshots

*(Add screenshots/GIFs here showing CLI, MCP in action, media extraction, etc.)*

## Roadmap

- [x] Core CLI + Index
- [x] Multi-modal extraction
- [x] MCP server
- [ ] VS Code extension
- [ ] Advanced embeddings & RAG
- [ ] Team collaboration features

## Contributing

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for details.

## License

MIT © [Oshadha345](https://github.com/Oshadha345)

---

**Made with ❤️ for the AI developer community**
