#!/usr/bin/env python3
"""
Save Claude's classified articles to SQLite.

Reads JSON from stdin. Expected format:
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

Valid article_type values: LLM/NLP, CV, RL/AGENTS, AI_RESEARCH.
Other is silently skipped.

Usage:
    echo '[...]' | python tools/save_articles.py
    python tools/save_articles.py < classified.json
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import db

VALID_TYPES = {"LLM/NLP", "CV", "RL/AGENTS", "AI_RESEARCH"}


def main() -> None:
    db.init_db()

    try:
        data = json.load(sys.stdin)
    except json.JSONDecodeError as e:
        print(json.dumps({"error": f"Invalid JSON: {e}"}), file=sys.stderr)
        sys.exit(1)

    if not isinstance(data, list):
        print(json.dumps({"error": "Expected JSON array"}), file=sys.stderr)
        sys.exit(1)

    fetched_count = len(data)
    saved_count = 0
    skipped_other = 0
    updated_count = 0

    for item in data:
        art_type = item.get("article_type", "Other")
        if art_type not in VALID_TYPES:
            skipped_other += 1
            continue

        score = item.get("score")
        if score is not None:
            try:
                score = int(score)
                score = max(1, min(10, score))
            except (ValueError, TypeError):
                score = None

        is_new = db.upsert_article(
            arxiv_id=item.get("arxiv_id", ""),
            title=item.get("title", ""),
            link=item.get("link", ""),
            author=item.get("author", ""),
            pub_date=item.get("pub_date", ""),
            summary=item.get("summary", ""),
            categories=item.get("categories", ""),
            article_type=art_type,
            score=score,
        )
        if is_new:
            saved_count += 1
        else:
            updated_count += 1

    db.log_import(fetched_count=fetched_count, saved_count=saved_count)

    result = {
        "fetched": fetched_count,
        "saved_new": saved_count,
        "updated": updated_count,
        "skipped_other": skipped_other,
    }
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
