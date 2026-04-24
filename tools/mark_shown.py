#!/usr/bin/env python3
"""
Mark an article as shown after Telegram notification.

Usage:
    python tools/mark_shown.py --id "2304.12345"
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import db


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--id", required=True, help="ArXiv ID of the article")
    args = parser.parse_args()

    db.init_db()

    try:
        db.mark_shown(args.id)
        print(json.dumps({"ok": True, "arxiv_id": args.id}))
    except Exception as e:
        print(json.dumps({"error": str(e)}), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
