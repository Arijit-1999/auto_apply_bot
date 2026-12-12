---
name: application-tracker
description: Checks your Applied Jobs pages on Naukri and LinkedIn for recruiter views or shortlists, updates applied_jobs.csv, and reports to Telegram.
---

# Application Tracker Skill

Run in a fresh `flash_lite` session. Keep outputs terse.

## Steps
1. Read `data/applied_jobs.csv` once to see previously applied roles.
2. Use the `browser` subagent (`Model="flash_lite"`) with at most **4 tabs open at once**:
   - Naukri: `https://www.naukri.com/myapply/historypage` (or Applied Jobs section)
   - LinkedIn: `https://www.linkedin.com/my-items/saved-jobs/?cardType=APPLIED`
3. If a platform is logged out or asks for CAPTCHA/OTP, skip it and note it in the report.
4. Note any status updates (e.g., *Application Viewed*, *Resume Downloaded*, *Shortlisted*, *No Longer Accepting*) and update the `notes` column in `data/applied_jobs.csv` for matching rows.
5. Close all opened tabs and send a short Telegram summary via:
   `python scripts/tg_notify.py "<status_summary>"`
