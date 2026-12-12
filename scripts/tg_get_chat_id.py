"""Fetch your Telegram CHAT_ID after you send any message to your new bot."""

from __future__ import annotations

import json
import os
import urllib.request
from pathlib import Path

from tg_notify import load_env


def main() -> int:
    load_env()
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    if not token:
        print("Set TELEGRAM_BOT_TOKEN in .env first, then re-run.")
        return 1

    url = f"https://api.telegram.org/bot{token}/getUpdates"
    with urllib.request.urlopen(url, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    results = data.get("result", [])
    if not results:
        print("No messages found yet. Open Telegram, send 'hi' to your bot, and run this again.")
        return 1

    latest = results[-1]
    msg = latest.get("message") or latest.get("edited_message") or {}
    chat = msg.get("chat", {})
    chat_id = chat.get("id")
    username = chat.get("username") or chat.get("first_name")
    print(f"Found chat: {username} | TELEGRAM_CHAT_ID={chat_id}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
