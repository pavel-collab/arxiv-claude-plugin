#!/usr/bin/env python3
"""
Send an ArXiv article notification to Telegram.

Reads article data from stdin as JSON:
{
  "arxiv_id": "2304.12345",
  "title": "...",
  "link": "https://arxiv.org/abs/...",
  "author": "...",
  "pub_date": "2026-04-20",
  "article_type": "LLM/NLP",
  "score": 8,
  "summary_ru": "Краткое содержание на русском..."
}

Reads credentials from tools/.credentials (TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID).

Usage:
    echo '{...}' | python tools/send_telegram.py
    python tools/send_telegram.py < article.json
"""

import json
import os
import sys
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent / ".credentials")

TELEGRAM_API = "https://api.telegram.org/bot{token}/sendMessage"


def send_message(token: str, chat_id: str, text: str) -> dict:
    url = TELEGRAM_API.format(token=token)
    resp = requests.post(
        url,
        json={"chat_id": chat_id, "text": text, "parse_mode": "HTML"},
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json()


def format_message(data: dict) -> str:
    title = data.get("title", "")
    link = data.get("link", "")
    author = data.get("author", "")
    pub_date = data.get("pub_date", "")
    art_type = data.get("article_type", "")
    score = data.get("score")
    summary_ru = data.get("summary_ru", "")

    score_str = f" | Оценка: {score}/10" if score else ""

    return (
        f"<b>ArXiv статья:</b>\n\n"
        f"<b>Заголовок:</b> {title}\n"
        f"<b>Авторы:</b> {author}\n"
        f"<b>Дата:</b> {pub_date}\n"
        f"<b>Тема:</b> {art_type}{score_str}\n\n"
        f"<b>Краткое содержание:</b>\n{summary_ru}\n\n"
        f"<b>Ссылка:</b> {link}"
    )


def main() -> None:
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    chat_id = os.environ.get("TELEGRAM_CHAT_ID")

    if not token or not chat_id:
        print(json.dumps({"error": "TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID not set"}), file=sys.stderr)
        sys.exit(1)

    try:
        data = json.load(sys.stdin)
    except json.JSONDecodeError as e:
        print(json.dumps({"error": f"Invalid JSON: {e}"}), file=sys.stderr)
        sys.exit(1)

    try:
        text = format_message(data)
        result = send_message(token, chat_id, text)
        print(json.dumps({"ok": True, "message_id": result.get("result", {}).get("message_id")}))
    except requests.HTTPError as e:
        print(json.dumps({"error": f"Telegram API error: {e}"}), file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(json.dumps({"error": str(e)}), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
