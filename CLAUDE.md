# arxiv-claude-plugin

Claude Code plugin for automated ArXiv paper monitoring, classification, scoring, and Telegram notifications.

## What This Is

A Claude Code plugin — not a skill (prompt-only) and not an MCP server (tool-only).
A plugin bundles **skills** (slash commands), **hooks** (lifecycle automation), and **tools** (credential-isolated shell scripts) into one installable package.

Claude handles all ML logic: paper analysis, classification, scoring, translation.
Credentials (Telegram) are stored in `.credentials` and never exposed to Claude's context.

## Plugin Structure

```
arxiv-claude-plugin/
├── manifest.json               # Plugin metadata and entry point
├── CLAUDE.md                   # This file
├── skills/
│   ├── arxiv-import/
│   │   └── SKILL.md            # /arxiv-import — fetch + classify + score papers
│   ├── arxiv-classify/
│   │   └── SKILL.md            # /arxiv-classify — reclassify a paper
│   ├── arxiv-notify/
│   │   └── SKILL.md            # /arxiv-notify — translate + send to Telegram
│   ├── arxiv-status/
│   │   └── SKILL.md            # /arxiv-status — pipeline stats
│   └── arxiv-review/
│       └── SKILL.md            # /arxiv-review — interactive review
├── hooks/
│   └── hooks.json              # SessionStart: check schedule, suggest /arxiv-import
├── tools/
│   ├── fetch_articles.py       # ArXiv RSS → JSON stdout
│   ├── save_articles.py        # Write Claude's classifications to local DB (SQLite)
│   ├── get_pending.py          # Read articles pending notification
│   ├── mark_shown.py           # Mark article as shown after Telegram send
│   ├── send_telegram.py        # Send formatted HTML message to Telegram
│   ├── check_schedule.py       # Check if 24h passed since last import
│   ├── status.py               # Aggregate stats for /arxiv-status
│   └── db.py                   # SQLite schema and helpers
├── .credentials.example        # Template — copy to .credentials and fill in
└── requirements.txt            # Python deps for tools/
```

## Data Flow

```
/arxiv-import:
  fetch_articles.py (ArXiv RSS) → JSON → Claude classifies + scores → save_articles.py → SQLite

/arxiv-notify:
  get_pending.py (SQLite) → JSON → Claude translates + formats → send_telegram.py (Telegram API)

/arxiv-status:
  status.py → stats JSON → Claude renders summary table

SessionStart hook:
  check_schedule.py → if >24h since last import → inject reminder into Claude context
```

## Credential Isolation

Credentials live in `tools/.credentials` (gitignored). Claude **cannot** read this file.
Scripts load credentials via `python-dotenv` internally and only print structured JSON to stdout.

```
tools/.credentials
  TELEGRAM_BOT_TOKEN=...
  TELEGRAM_CHAT_ID=...
```

## Article Status Flow

```
fetched → classified → pending_notify → shown
```

Stored in SQLite (`tools/arxiv.db`, gitignored).

## Classification Labels

- `LLM/NLP` — language models, NLP, text generation, RAG, fine-tuning, transformers
- `CV` — computer vision, image/video, detection, segmentation, diffusion models
- `RL/AGENTS` — reinforcement learning, AI agents, multi-agent systems, robotics
- `AI_RESEARCH` — other AI/ML: architectures, training methods, optimization, benchmarks, safety
- `Other` — filtered out, not stored

## Scoring (1–10)

- 1–3: trivial applications, minor optimizations, narrow domain AI
- 4–6: solid research (RAG, safety, agents, domain applications)
- 7–8: new architectures, SOTA results, significant methodology advances
- 9–10: breakthrough methods, new training paradigms, major LLM advances

## RSS Sources

Fetches from multiple ArXiv RSS category feeds:
- `cs.AI` — Artificial Intelligence
- `cs.LG` — Machine Learning
- `cs.CL` — Computation and Language (NLP)
- `cs.CV` — Computer Vision
- `cs.RO` — Robotics

## Running the Plugin (Development)

```bash
# Install Python deps
pip install -r requirements.txt

# Configure credentials
cp tools/.credentials.example tools/.credentials
# fill in TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID

# Install plugin
bash install.sh

# Then use slash commands inside any Claude Code session:
# /arxiv-import
# /arxiv-status
# /arxiv-notify
```

## Development Notes

- All `tools/*.py` scripts are designed to be run standalone (testable without Claude).
- Scripts output JSON to stdout, errors to stderr. Exit code 0 = success, 1 = error.
- Claude receives only stdout. Credentials, stack traces, and debug logs go to stderr.
- SQLite DB path defaults to `tools/arxiv.db`. Override with `ARXIV_PLUGIN_DB` env var.
- Scheduled import uses `check_schedule.py` via SessionStart hook — no external cron needed.
- No API key required — ArXiv RSS feeds are publicly accessible.
