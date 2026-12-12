# AutoApply Agent

Lightweight, zero-API-key job application agent powered by **Google Antigravity** (`flash` + Browser subagent) and controlled remotely via **Telegram**.

It automates job discovery, Easy Apply / Naukri applications, daily profile boosting, recruiter-view tracking, and tailored interview prep—while keeping your personal data local and out of version control.

---

## Features

- **Autonomous Job Applying (`/apply`)** — Searches and applies on Naukri, LinkedIn (Easy Apply), and Indeed using your profile & resume, deduplicating against `data/applied_jobs.csv` and respecting a max-4-tabs 8GB RAM limit.
- **Dry-Run Job Scout (`/scout`)** — Finds matching roles without applying and sends links directly to Telegram.
- **Naukri Profile Booster (`/boost`)** — Refreshes your Naukri profile daily so you stay near the top of recruiter searches.
- **Application Tracker (`/check`)** — Checks Applied Jobs pages on Naukri and LinkedIn for recruiter views or shortlists and updates `data/applied_jobs.csv`.
- **Interview Prep (`/prep`)** — Generates a concise, phone-readable interview cheat sheet tailored to a company, role, or pasted JD.
- **Telegram Remote Control** — Trigger runs, check `/status`, or `/stop` an active run safely from your phone.

---

## Project Structure

```text
AutoApply_Agent/
├── .agents/skills/              # Antigravity agent skills
│   ├── job-applier/SKILL.md
│   ├── job-scout/SKILL.md
│   ├── naukri-profile-booster/SKILL.md
│   ├── application-tracker/SKILL.md
│   └── interview-prep/SKILL.md
├── data/                        # Candidate data (personal files are gitignored)
│   ├── profile.example.json
│   ├── master_profile_memory.example.md
│   └── applied_jobs.example.csv
├── scripts/
│   ├── telegram_bridge.py       # Long-polling Telegram worker + auto-reload supervisor
│   ├── tg_get_chat_id.py        # Helper to fetch your Telegram chat ID
│   └── tg_notify.py             # Sends progress and daily summaries to Telegram
├── .env.example                 # Telegram environment template
├── requirements.txt             # Python dependencies
└── README.md
```

---

## Prerequisites

- **Google Antigravity** installed and signed in
- **Google Chrome** (used by Antigravity's Browser subagent)
- **Python 3.10+**
- **A Telegram account** (for remote commands & notifications)

---

## Setup Guide

### 1. Clone & Install Dependencies

```powershell
git clone <your-repo-url>
cd AutoApply_Agent
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Configure Your Candidate Profile & Resume

Personal data files are excluded via `.gitignore`. Copy the example templates and fill in your details:

```powershell
Copy-Item data/profile.example.json data/profile.json
Copy-Item data/master_profile_memory.example.md data/master_profile_memory.md
Copy-Item data/applied_jobs.example.csv data/applied_jobs.csv
```

1. Edit `data/profile.json` with your name, contact info, target roles, locations, `current_ctc_lpa`, `expected_ctc_lpa`, `notice_period_days`, and per-session limits.
2. Edit `data/master_profile_memory.md` with your career summary, tech stack, and common screening answers.
3. Place your resume at `data/resume.pdf` (matching `candidate.resume_path` in `data/profile.json`).

### 3. Configure Telegram Bot

1. Message `@BotFather` on Telegram and run `/newbot` to get your `TELEGRAM_BOT_TOKEN`.
2. Copy `.env.example` to `.env` and paste your token:
   ```powershell
   Copy-Item .env.example .env
   ```
3. Open a chat with your new bot on Telegram and send any message (e.g. `hi`).
4. Run the helper script to retrieve your numeric chat ID:
   ```powershell
   python scripts/tg_get_chat_id.py
   ```
5. Paste the printed `TELEGRAM_CHAT_ID` into `.env`.

### 4. Log Into Job Portals

Open Chrome and log into **Naukri**, **LinkedIn**, and **Indeed** once so your session cookies are active for the Browser subagent.

---

## How to Use

### Option A: Remote Control via Telegram (Recommended)

1. Open the `AutoApply_Agent` folder in **Antigravity** (`File -> Open Folder`).
2. Open Antigravity's integrated terminal and activate your virtual environment:
   ```powershell
   .\.venv\Scripts\Activate.ps1
   python scripts/telegram_bridge.py
   ```
   > **Important:** Run `telegram_bridge.py` from **inside Antigravity's terminal** so `ANTIGRAVITY_LS_ADDRESS` and `ANTIGRAVITY_CSRF_TOKEN` are available to launch new agent sessions. Your computer must also stay awake with Antigravity open while the bridge is listening (on Windows, set Power & Sleep -> *"When plugged in, put my device to sleep after"* to **Never** if you want to trigger runs while away from your desk).
3. Send commands to your bot from Telegram:

| Command | Description |
| :--- | :--- |
| `/apply [n]` | Apply to matching jobs (optional `n` overrides `per_session_max_applied`) |
| `/scout` | Dry-run: find matching jobs and send links without applying |
| `/boost` | Refresh your Naukri profile for today |
| `/check` | Check Applied Jobs status on Naukri & LinkedIn |
| `/prep <role/JD>` | Generate a tailored interview cheat sheet |
| `/status` | Show total, applied, manual-needed, and skipped counts |
| `/stop` | Safely halt the active run after the current job |
| `/help` | List all available commands |

### Option B: Run Directly in Antigravity Chat

You can also invoke any skill directly in an Antigravity conversation without Telegram, for example:
- *"Read `.agents/skills/job-applier/SKILL.md` and run a session."*
- *"Run the job-scout skill and show me today's top matches."*
- *"Use interview-prep for Senior Python Backend Engineer at <Company>."*

---

## Privacy & Security

The `.gitignore` is configured to exclude all sensitive and personal files from git:
- `.env` (Telegram bot token & chat ID)
- `data/profile.json`, `data/master_profile_memory.md`, `data/resume.pdf`, `data/resume.tex`, `data/applied_jobs.csv`
- `.venv/`, `chrome_profile/`, `scratch/`, `STOP_FLAG`, and logs

Always run `git status` before pushing to confirm only code, skills, and `*.example.*` templates are tracked.
