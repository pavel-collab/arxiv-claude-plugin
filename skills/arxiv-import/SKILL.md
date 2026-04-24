---
name: arxiv-import
preamble-tier: 2
version: 1.0.0
description: |
  Fetch ArXiv articles from RSS feeds, classify and score them (LLM/NLP / CV / RL/AGENTS / AI_RESEARCH / Other),
  and save non-Other articles to the local SQLite DB as pending_notify.
---

# /arxiv-import

Fetch recent ArXiv articles, classify them, and save to local DB.

## Steps

1. **Fetch** raw articles from ArXiv RSS:
   ```bash
   python tools/fetch_articles.py
   ```
   This prints a JSON array. Each item has: `arxiv_id`, `title`, `link`, `author`, `pub_date`, `summary`, `categories`.

2. **Classify and score** each article using your judgment. For each item add:

   **`article_type`** — one of:
   - `LLM/NLP` — language models, NLP, text generation, transformers, RAG, fine-tuning, tokenization
   - `CV` — computer vision, image/video processing, object detection, segmentation, diffusion models for images
   - `RL/AGENTS` — reinforcement learning, AI agents, multi-agent systems, autonomous systems, robotics
   - `AI_RESEARCH` — other AI/ML research: new architectures, training methods, optimization, benchmarks, AI safety, interpretability
   - `Other` — not related to AI/ML (pure math, physics, bio without AI, etc.)

   **`score`** — integer 1–10 interest level:
   - 1–3: trivial applications, minor optimizations, narrow domain AI
   - 4–6: solid research in RAG, safety, agents, domain applications
   - 7–8: new architectures, SOTA results, significant methodology advances
   - 9–10: breakthrough methods, new training paradigms, major LLM advances

3. **Filter**: remove all items with `article_type: "Other"` from the list.

4. **Save** the classified list by piping JSON to save_articles.py:
   ```bash
   python tools/save_articles.py << 'EOF'
   [
     {
       "arxiv_id": "2304.12345",
       "title": "...",
       "link": "https://arxiv.org/abs/2304.12345",
       "author": "...",
       "pub_date": "2026-04-20",
       "summary": "...",
       "categories": "cs.AI, cs.LG",
       "article_type": "LLM/NLP",
       "score": 8
     },
     ...
   ]
   EOF
   ```
   The script prints a summary: `{"fetched": N, "saved_new": M, "updated": K, "skipped_other": J}`.

5. **Report** to user:
   - How many fetched total
   - How many classified per category (with avg score)
   - How many new saved vs updated vs skipped

## Notes
- Run from the plugin root directory: `cd /path/to/arxiv-claude-plugin`
- If fetch fails, check network connectivity to rss.arxiv.org.
- `save_articles.py` is idempotent: re-importing already-saved articles updates metadata without changing their notification status.
- Articles with `score >= 7` are high priority for notification.
