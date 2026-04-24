#!/usr/bin/env python3
"""
Fetch recent ArXiv articles via RSS and print JSON to stdout.

Fetches from multiple CS categories and deduplicates by arxiv ID.
Outputs JSON array to stdout. Errors go to stderr.

Usage:
    python tools/fetch_articles.py
    python tools/fetch_articles.py --max-per-feed 50
    python tools/fetch_articles.py --categories cs.AI cs.CL
"""

import argparse
import json
import re
import sys
from datetime import datetime

import feedparser

DEFAULT_CATEGORIES = ["cs.AI", "cs.LG", "cs.CL", "cs.CV", "cs.RO"]
RSS_URL = "https://rss.arxiv.org/rss/{category}"


def extract_arxiv_id(link: str) -> str:
    """Extract arxiv ID from abs URL like https://arxiv.org/abs/2304.12345."""
    match = re.search(r"arxiv\.org/abs/([^\s?#]+)", link)
    if match:
        return match.group(1)
    # fallback: use the raw link stripped of protocol
    return link.split("/")[-1]


def fetch_category(category: str, max_results: int) -> list[dict]:
    url = RSS_URL.format(category=category)
    feed = feedparser.parse(url)

    articles = []
    for entry in feed.entries[:max_results]:
        link = entry.get("link", "")
        arxiv_id = extract_arxiv_id(link)

        pub_date = ""
        if hasattr(entry, "published_parsed") and entry.published_parsed:
            pub_date = datetime(*entry.published_parsed[:6]).strftime("%Y-%m-%d")
        elif hasattr(entry, "updated_parsed") and entry.updated_parsed:
            pub_date = datetime(*entry.updated_parsed[:6]).strftime("%Y-%m-%d")

        author = ""
        if hasattr(entry, "author"):
            author = entry.author
        elif hasattr(entry, "authors"):
            author = ", ".join(a.get("name", "") for a in entry.authors)

        # summary may contain HTML tags from ArXiv
        summary = entry.get("summary", "").strip()
        summary = re.sub(r"<[^>]+>", "", summary)  # strip HTML

        title = entry.get("title", "").replace("\n", " ").strip()

        # Get categories from tags
        tags = entry.get("tags", [])
        cats = [t.get("term", "") for t in tags if t.get("term")]

        articles.append({
            "arxiv_id": arxiv_id,
            "title": title,
            "link": link,
            "author": author,
            "pub_date": pub_date,
            "summary": summary,
            "categories": ", ".join(cats) if cats else category,
        })

    return articles


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--categories", nargs="+", default=DEFAULT_CATEGORIES,
        help="ArXiv RSS categories to fetch (e.g. cs.AI cs.LG)"
    )
    parser.add_argument(
        "--max-per-feed", type=int, default=30,
        help="Max articles per RSS feed"
    )
    args = parser.parse_args()

    seen_ids: set[str] = set()
    all_articles: list[dict] = []

    for category in args.categories:
        try:
            articles = fetch_category(category, args.max_per_feed)
            for art in articles:
                if art["arxiv_id"] not in seen_ids:
                    seen_ids.add(art["arxiv_id"])
                    all_articles.append(art)
        except Exception as e:
            print(f"Warning: failed to fetch {category}: {e}", file=sys.stderr)

    print(json.dumps(all_articles, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
