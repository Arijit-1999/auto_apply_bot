---
name: job-applier
description: Autonomous Phase 1 job application workflow for Naukri, LinkedIn (Easy Apply), and Indeed with 8GB RAM tab limits, duplicate tracking, and Telegram reporting.
---

# Job Applier Skill (Phase 1)

Follow this playbook step-by-step. Each `/apply` already runs in a **fresh `flash_lite` session**—keep token usage minimal:
- **Read Once:** Read `data/profile.json`, `data/master_profile_memory.md`, and `data/applied_jobs.csv` **once** at the start; do not re-read them on every job.
- **Stay Terse:** Keep internal thoughts and tool prompts short; do not summarize full job descriptions.
- **Session Counter Starts at 0:** At the start of every `/apply` run, your session counters (`applied_total=0, naukri=0, linkedin=0, indeed=0`) start at **0**. **NEVER** count existing rows in `data/applied_jobs.csv` toward this session's limit!
- **Must Actually Browse & Apply:** You MUST open Naukri, LinkedIn, and Indeed in the browser, search for fresh listings, skip any URL already in `data/applied_jobs.csv`, and apply to **new** jobs.
- **Report Only This Session:** Your final Telegram summary must list **only** the jobs newly processed in **this** run—never re-report old rows from `data/applied_jobs.csv`. If 0 new jobs were applied, report `Applied: 0` with the real reason.

## 1. Pre-Flight Setup
1. Read `data/profile.json` and `data/master_profile_memory.md` to get candidate details, target roles, locations, CTC, notice period, and `automation_limits`.
2. Check if `STOP_FLAG` exists in the workspace root; if it exists, abort immediately and notify Telegram.
3. Read `data/applied_jobs.csv` so you never apply to a URL or `(company, role)` already logged.
4. Confirm `data/resume.pdf` exists in the workspace.

## 2. Strict 8GB RAM & Browser Rules
- Use the `browser` subagent with `Model="flash"` for browsing and form filling.
- **Max 4 Tabs Rule:** Never open more than 4 job tabs at once. Close finished tabs before opening new ones.
- **Session Cap:** Stop as soon as `per_session_max_applied` (actual `applied` submissions—`skipped` jobs do not count against this) or `max_jobs_to_inspect_per_session` is reached, or when each platform's `per_platform_max` for this session is reached.
- **Login & CAPTCHA Rule:**
  - Never try to bypass CAPTCHAs, Cloudflare challenges, or OTPs.
  - If a platform is logged out or asks for OTP/CAPTCHA, skip that platform for this run, note it in the final Telegram report, and move on.

## 3. Platform Order & Rules
Process platforms in order: **Naukri** -> **LinkedIn (Easy Apply only)** -> **Indeed**.

For each job listing:
1. Check `STOP_FLAG` before starting the job.
2. Check `data/applied_jobs.csv`—skip if already logged.
3. Compare the JD against `data/profile.json`, `data/master_profile_memory.md`, and `data/resume.tex`. Skip if match is clearly below `min_match_score_percent` or requires incompatible experience.
4. **External Account-Walls:** If clicking Apply redirects to Workday, Taleo, iCIMS, or any portal requiring new account creation + email verification, do NOT register. Log it in `data/applied_jobs.csv` as `manual_needed` with the URL and move on.
5. **Standard Forms:** Fill fields from `data/profile.json` and `data/master_profile_memory.md`, and upload `data/resume.pdf`.
6. **Log Immediately:** Append every processed job (`timestamp,platform,company,role,url,status,notes`) to `data/applied_jobs.csv` with `status` in `{applied, skipped, manual_needed}`.

## 4. End-of-Run Cleanup & Telegram Report
1. Ensure all extra job tabs are closed.
2. Build a concise summary grouped by platform (`Naukri`, `LinkedIn`, `Indeed`):
   - **Applied (count):** Company - Role (Platform)
   - **Manual Action Needed (count):** Company - Role + direct URL
   - **Skipped (count):** brief summary of reasons
3. Send the summary via:
   `python scripts/tg_notify.py "<summary>"`
