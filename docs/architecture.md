# Architecture — Podcast Script Generator

## Data Flow

```
┌─────────────────────┐
│   User Input         │  Topics/ideas (text)
│   (CLI or Web)       │
└─────────┬───────────┘
          │
          v
┌─────────────────────┐
│   prompt_builder     │  Builds system prompt (podcast context)
│                      │  + user prompt (topics formatted)
└─────────┬───────────┘
          │
          v
┌─────────────────────┐
│   pauta_generator    │  Calls Claude API
│                      │  (anthropic.messages.create)
└─────────┬───────────┘
          │
          v
┌─────────────────────┐
│   pauta_formatter    │  Formats for terminal display
│                      │  Saves to output/*.md
└─────────┬───────────┘
          │
     ┌────┴────┐
     v         v
  Terminal    .md file
  output      (output/)
```

## Two Entry Points, Shared Core

```
main_cli.py ──┐
              ├──> src/prompt_builder.py
              ├──> src/pauta_generator.py
              ├──> src/pauta_formatter.py
main_web.py ──┘
```

Both versions use the exact same generation logic. The only difference is the I/O layer:
- **CLI**: `input()` for topics, `print()` for output
- **Web**: FastAPI endpoint receives JSON, returns JSON; frontend renders Markdown to HTML

## Key Design Decisions

| Decision | Reason |
|---|---|
| Raw Markdown output (not structured JSON) | Avoids fragile LLM output parsing; Markdown is both human-readable and renderable |
| System prompt in Python code | Versioned alongside the code; easy to iterate |
| Single `requirements.txt` for both versions | Simpler for a single developer |
| `marked.js` via CDN | No build step needed; lightweight Markdown-to-HTML rendering |
| Vanilla HTML/CSS/JS (no React/Vue) | Matches developer's current skill level |
