---
name: naukri-profile-booster
description: Refreshes your Naukri profile headline/resume so your profile stays at the top of daily recruiter searches.
---

# Naukri Profile Booster Skill

Run in a fresh `flash_lite` session. Keep outputs terse.

## Steps
1. Use the `browser` subagent (`Model="flash_lite"`) to open `https://www.naukri.com/mnjuser/profile`.
2. **Login/CAPTCHA Check:** If Naukri is logged out or asks for OTP/CAPTCHA, close the tab immediately and notify Telegram via `python scripts/tg_notify.py "Naukri profile boost skipped: login/OTP needed."`.
3. **Refresh Profile:**
   - Click **Edit** on **Resume Headline** (or **Profile Summary**), make a harmless no-op save (e.g., click **Save** without changing meaning), **OR** re-upload `data/resume.pdf` if needed.
   - Verify the page shows *"Profile last updated: Today"*.
4. **Cleanup & Notify:** Close the browser tab and run:
   `python scripts/tg_notify.py "Naukri profile refreshed for today."`
