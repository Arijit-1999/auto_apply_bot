---
name: job-scout
description: Dry-run job scanner that finds top matching roles on Naukri, LinkedIn, and Indeed without applying, and sends links to Telegram.
---

# Job Scout Skill (Dry-Run)

Run in a fresh `flash_lite` session. Do **not** submit any applications.

## Rules
- Read `data/profile.json`, `data/master_profile_memory.md`, and `data/applied_jobs.csv` **once** at the start.
- **Max 4 Tabs Rule:** Never open more than 4 tabs at once; close each job tab after reading it.
- Never bypass CAPTCHAs or logins; skip any blocked platform and note it.

## Steps
1. Using the `browser` subagent (`Model="flash_lite"`), search **Naukri**, **LinkedIn**, and **Indeed** using `target_roles` and `preferred_locations` from `data/profile.json`.
2. Skip any job already in `data/applied_jobs.csv`.
3. Pick up to **10** high-match jobs (>= `min_match_score_percent`).
4. Close all opened job tabs.
5. Send a clean Telegram list (Company | Role | Platform | Match % | Direct URL) using:
   `python scripts/tg_notify.py "<scout_summary>"`
