---
name: arxiv-status
preamble-tier: 1
version: 1.0.0
description: |
  Show arxiv-claude-plugin pipeline stats: total articles, pending notify, shown,
  breakdown by type, and last import time.
---

# /arxiv-status

Show pipeline statistics.

## Steps

1. Run:
   ```bash
   python tools/status.py
   ```

2. Format the JSON output as a readable summary table:

```
📊 ArXiv Assistant Status
──────────────────────────
Total saved:      87
  Pending notify: 12
  Shown:          75

By type:
  LLM/NLP:    38
  AI_RESEARCH: 24
  CV:          18
  RL/AGENTS:   7

Last import: 2026-04-24 14:30 (3.2h ago)
  Fetched: 120 | Saved new: 15
```

3. If DB is empty (total=0), suggest running `/arxiv-import`.
4. If `pending_notify` is 0, suggest running `/arxiv-import` or note all are shown.
5. If `last_import` is null, note that no import has been run yet.
