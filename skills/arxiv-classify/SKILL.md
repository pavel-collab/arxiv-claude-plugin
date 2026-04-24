---
name: arxiv-classify
preamble-tier: 2
version: 1.0.0
description: |
  Reclassify one or more saved ArXiv articles without re-fetching from RSS.
  Used to correct misclassifications or adjust scores interactively.
---

# /arxiv-classify

Reclassify one or more articles already in the DB.

This skill is for correcting misclassifications or scores without re-fetching.

## Usage

- `/arxiv-classify` — show all saved articles with their current type/score, ask which to reclassify
- `/arxiv-classify "partial title"` — reclassify specific article

## Steps

1. **Get current state**:
   ```bash
   python tools/get_pending.py --limit 50
   ```

2. **Show** the user the list with titles, types, and scores. Ask which to reclassify, or accept title from command argument.

3. **Reclassify**: for each selected article, ask the user for the new type and/or score.

4. **Update** by calling save_articles.py with corrected data (upsert — updates type/score, keeps status):
   ```bash
   python tools/save_articles.py << 'EOF'
   [
     {
       "arxiv_id": "2304.12345",
       "title": "...",
       "link": "https://arxiv.org/abs/2304.12345",
       "author": "...",
       "pub_date": "...",
       "summary": "...",
       "categories": "...",
       "article_type": "CV",
       "score": 7
     }
   ]
   EOF
   ```

5. **Confirm** the update to the user.

## Notes
- Valid types: `LLM/NLP`, `CV`, `RL/AGENTS`, `AI_RESEARCH`.
- If user changes type to `Other`, the article stays in DB with its current status — no auto-delete.
- Reclassification does not reset notification status.
- Score must be 1–10.
