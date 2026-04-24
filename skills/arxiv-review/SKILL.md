---
name: arxiv-review
preamble-tier: 2
version: 1.0.0
description: |
  Interactively review pending ArXiv articles before sending to Telegram.
  For each: send now, keep pending, reclassify, or rescore.
---

# /arxiv-review

Interactive review of pending articles before sending to Telegram.

Lets you preview each article and decide: send now, skip, reclassify, or change score.

## Steps

1. **Get pending** articles:
   ```bash
   python tools/get_pending.py --limit 20
   ```

2. **Show all** pending articles as a numbered list:
   - Index, Title (truncated to 80 chars)
   - Type | Score
   - Authors (first author)
   - Link

3. **Ask user** to pick articles to act on (by number or range like `1-3`), or a command:
   - `s <n>` / send — translate and send article N to Telegram
   - `k` / keep all — leave all as pending_notify
   - `r <n>` — reclassify article N
   - `score <n> <1-10>` — update score for article N
   - `x` / done — finish review

4. For `send` action: translate summary to Russian, send via `send_telegram.py`, then mark shown via `mark_shown.py`.

5. For `reclassify`: ask for new type, update via `save_articles.py` with corrected data.

6. For `score`: update via `save_articles.py` with new score.

7. **Summary** at the end: how many sent, kept, reclassified.

## Notes
- Show articles sorted by score DESC (already handled by get_pending.py).
- Prefer showing full list first, then processing choices.
- For `send`, translate concisely: what problem, what method, what result.
