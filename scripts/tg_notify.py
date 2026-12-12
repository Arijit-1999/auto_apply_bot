"""Send a Telegram message or document using .env credentials (zero external deps)."""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent


def load_env(env_path: Path | None = None) -> None:
    path = env_path or (ROOT_DIR / ".env")
    if not path.exists():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def send_message(text: str, parse_mode: str | None = None) -> dict:
    load_env()
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if not token or not chat_id:
        raise RuntimeError("Missing TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID in .env")

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload: dict[str, object] = {
        "chat_id": chat_id,
        "text": text[:4096],
        "disable_web_page_preview": True,
    }
    if parse_mode:
        payload["parse_mode"] = parse_mode

    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> int:
    parser = argparse.ArgumentParser(description="Send a notification to Telegram.")
    parser.add_argument("message", nargs="?", help="Message text (or pass --file)")
    parser.add_argument("--file", help="Read message text from a file")
    args = parser.parse_args()

    text = args.message
    if args.file:
        text = Path(args.file).read_text(encoding="utf-8")
    if not text:
        print("Error: provide a message or --file", file=sys.stderr)
        return 1

    try:
        send_message(text)
        print("Sent to Telegram.")
        return 0
    except urllib.error.HTTPError as exc:
        print(f"Telegram HTTP error {exc.code}: {exc.read().decode('utf-8', 'ignore')}", file=sys.stderr)
        return 1
    except Exception as exc:
        print(f"Failed to send Telegram message: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
