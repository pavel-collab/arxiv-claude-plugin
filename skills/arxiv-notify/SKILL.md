---
name: arxiv-notify
preamble-tier: 2
version: 1.0.0
description: |
  Translate pending ArXiv articles to Russian and send formatted HTML notifications to Telegram.
  Marks each sent article as shown.
---

# /arxiv-notify

Translate pending articles to Russian and send to Telegram.

Articles are ordered by score (highest first), so the most interesting articles go first.

## Steps

1. **Get pending** articles:
   ```bash
   python tools/get_pending.py --limit 5
   ```
   Prints JSON array sorted by score DESC. If empty — report "No pending articles" and stop.

2. **For each article** in the list:

   a. **Translate** the `summary` field to Russian. Write a concise, informative summary (3–5 sentences max). Focus on: what problem is solved, method used, key result or contribution.

   b. **Send to Telegram** by piping JSON to send_telegram.py:
      ```bash
      python tools/send_telegram.py << 'EOF'
      {
        "arxiv_id": "2304.12345",
        "title": "...",
        "link": "https://arxiv.org/abs/2304.12345",
        "author": "...",
        "pub_date": "2026-04-20",
        "article_type": "LLM/NLP",
        "score": 8,
        "summary_ru": "Краткое содержание на русском..."
      }
      EOF
      ```

   c. **Mark as shown**:
      ```bash
      python tools/mark_shown.py --id "2304.12345"
      ```

3. **Report**: how many sent successfully, any errors.

## Notes
- Stop on first Telegram error (don't mark as shown if send failed).
- If `get_pending.py` returns empty list, suggest running `/arxiv-import` first.
- Translate summary faithfully but concisely — Telegram messages should be readable, not academic.
- Prioritize articles with score >= 7 if sending selectively.
