"""Lightweight Telegram long-polling bridge to trigger Antigravity job-applier runs.

Run this from inside an Antigravity terminal so ANTIGRAVITY_LS_ADDRESS and
ANTIGRAVITY_CSRF_TOKEN are available for CreateConversation.
"""

from __future__ import annotations

import csv
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

from tg_notify import load_env, send_message

ROOT_DIR = Path(__file__).resolve().parent.parent
STOP_FLAG = ROOT_DIR / "STOP_FLAG"
APPLIED_CSV = ROOT_DIR / "data" / "applied_jobs.csv"


def tg_get_updates(token: str, offset: int | None) -> list[dict]:
    url = f"https://api.telegram.org/bot{token}/getUpdates?timeout=30"
    if offset is not None:
        url += f"&offset={offset}"
    with urllib.request.urlopen(url, timeout=40) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    return payload.get("result", [])


SKILL_PROMPTS: dict[str, tuple[str, str]] = {
    "/apply": (
        "AutoApply Daily Run",
        "Read and follow the job-applier skill (.agents/skills/job-applier/SKILL.md). "
        "Use data/profile.json, data/master_profile_memory.md, and data/applied_jobs.csv, "
        "respect the max-4-tabs 8GB RAM rule, and send the final summary to Telegram "
        "using scripts/tg_notify.py.",
    ),
    "/boost": (
        "Naukri Profile Boost",
        "Read and follow .agents/skills/naukri-profile-booster/SKILL.md and notify Telegram via scripts/tg_notify.py.",
    ),
    "/scout": (
        "Job Scout Dry-Run",
        "Read and follow .agents/skills/job-scout/SKILL.md and send matching job links to Telegram via scripts/tg_notify.py.",
    ),
    "/check": (
        "Application Status Check",
        "Read and follow .agents/skills/application-tracker/SKILL.md and send status updates to Telegram via scripts/tg_notify.py.",
    ),
}


def trigger_antigravity_run(title: str, prompt_text: str, model: str = "flash") -> str:
    ls_addr = os.environ.get("ANTIGRAVITY_LS_ADDRESS", "").strip()
    csrf = os.environ.get("ANTIGRAVITY_CSRF_TOKEN", "").strip()
    project_id = os.environ.get("ANTIGRAVITY_PROJECT_ID", "").strip()

    if not ls_addr or not csrf:
        return (
            "Antigravity server env vars not found. "
            "Start this bridge from Antigravity's terminal so commands can launch new sessions."
        )

    body: dict[str, object] = {
        "title": title,
        "model": model,
        "tags": ["autoapply"],
        "prompt": [{"text": prompt_text}],
    }
    if project_id:
        body["projectId"] = project_id

    req = urllib.request.Request(
        f"http://{ls_addr}/product.v1.ConversationService/CreateConversation",
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Connect-Protocol-Version": "1",
            "x-antigravity-csrf-token": csrf,
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        result = json.loads(resp.read().decode("utf-8"))
    conv_id = result.get("conversation", {}).get("id", "unknown")
    return f"Started new Antigravity ({model}) session: {conv_id}"


def read_status_summary() -> str:
    if not APPLIED_CSV.exists():
        return "No applied_jobs.csv found yet."
    with APPLIED_CSV.open("r", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    total = len(rows)
    applied = sum(1 for r in rows if r.get("status", "").lower() == "applied")
    manual = sum(1 for r in rows if r.get("status", "").lower() == "manual_needed")
    skipped = sum(1 for r in rows if r.get("status", "").lower() == "skipped")
    return f"Total logged: {total} | Applied: {applied} | Manual needed: {manual} | Skipped: {skipped}"


def start_skill_session(title: str, prompt_text: str, label: str, model: str = "flash") -> None:
    send_message(f"Starting {label} in a fresh Antigravity ({model}) session...")
    try:
        msg = trigger_antigravity_run(title=title, prompt_text=prompt_text, model=model)
        send_message(msg)
    except Exception as exc:
        send_message(f"Could not start Antigravity session: {exc}")


def handle_command(text: str) -> None:
    parts = text.strip().split(maxsplit=1)
    cmd = parts[0].lower()
    arg = parts[1].strip() if len(parts) > 1 else ""

    if cmd in SKILL_PROMPTS:
        if cmd == "/apply" and STOP_FLAG.exists():
            STOP_FLAG.unlink()
        title, prompt_text = SKILL_PROMPTS[cmd]
        if cmd == "/apply" and arg.isdigit():
            prompt_text += f" Override per_session_max_applied for this run to {arg}."
        start_skill_session(title, prompt_text, cmd)
    elif cmd == "/prep":
        if not arg:
            send_message("Usage: /prep <company, role, or pasted JD>")
            return
        prompt_text = (
            "Read and follow .agents/skills/interview-prep/SKILL.md. "
            f"Target role/details: {arg}"
        )
        start_skill_session("Interview Prep", prompt_text, "/prep")
    elif cmd == "/stop":
        STOP_FLAG.write_text("stop", encoding="utf-8")
        send_message("Stop flag set. The current run will halt after its active job.")
    elif cmd == "/status":
        send_message(read_status_summary())
    elif cmd in ("/help", "/start"):
        send_message(
            "AutoApply Commands:\n"
            "/apply [n] - Apply to matching jobs (optional session limit n)\n"
            "/boost - Refresh Naukri profile for today\n"
            "/scout - Dry-run: find matching jobs without applying\n"
            "/check - Check Applied status on Naukri/LinkedIn\n"
            "/prep <role/JD> - Generate interview cheat sheet\n"
            "/status - Show applied/skipped counts\n"
            "/stop - Stop the active run safely"
        )


def run_worker() -> int:
    load_env()
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    allowed_chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if not token or not allowed_chat_id:
        print("Missing TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID in .env", flush=True)
        return 1

    print("Telegram bridge worker listening (long-polling)...", flush=True)
    offset: int | None = None
    while True:
        try:
            updates = tg_get_updates(token, offset)
            for upd in updates:
                offset = upd["update_id"] + 1
                msg = upd.get("message") or {}
                chat_id = str(msg.get("chat", {}).get("id", ""))
                text = (msg.get("text") or "").strip()
                if chat_id != allowed_chat_id or not text.startswith("/"):
                    continue
                handle_command(text)
        except urllib.error.HTTPError as exc:
            if exc.code == 409:
                print("409 Conflict: another bridge instance is polling. Retrying in 10s...", flush=True)
                time.sleep(10)
            else:
                print(f"Telegram HTTP error {exc.code}", flush=True)
                time.sleep(5)
        except urllib.error.URLError:
            time.sleep(5)
        except KeyboardInterrupt:
            print("Worker stopped.", flush=True)
            return 0
        except Exception as exc:
            print(f"Bridge error: {exc}", flush=True)
            time.sleep(5)


def _watched_mtimes() -> dict[Path, float]:
    files = [Path(__file__).resolve(), ROOT_DIR / ".env"]
    return {f: f.stat().st_mtime for f in files if f.exists()}


def watch_and_supervise() -> int:
    """Run the bridge worker and auto-reload on file edits or unexpected exits."""
    print("Starting Telegram bridge supervisor (auto-reload enabled)...", flush=True)
    mtimes = _watched_mtimes()
    proc = subprocess.Popen([sys.executable, __file__, "--worker"])

    try:
        while True:
            time.sleep(2)
            current_mtimes = _watched_mtimes()
            if current_mtimes != mtimes:
                print("Detected change in script or .env; reloading bridge...", flush=True)
                mtimes = current_mtimes
                proc.terminate()
                proc.wait(timeout=5)
                proc = subprocess.Popen([sys.executable, __file__, "--worker"])
            elif proc.poll() is not None:
                code = proc.returncode
                print(f"Bridge worker exited ({code}); restarting in 3s...", flush=True)
                time.sleep(3)
                proc = subprocess.Popen([sys.executable, __file__, "--worker"])
    except KeyboardInterrupt:
        print("Shutting down Telegram bridge...", flush=True)
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
        return 0


if __name__ == "__main__":
    if "--worker" in sys.argv:
        raise SystemExit(run_worker())
    raise SystemExit(watch_and_supervise())
