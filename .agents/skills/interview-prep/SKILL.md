---
name: interview-prep
description: Generates a concise, phone-readable interview cheat sheet tailored to a target company/role/JD using your profile and resume.
---

# Interview Prep Skill

Generate a crisp, phone-friendly cheat sheet based on the user's request (`<company / role / JD>`).

## Steps
1. Read `data/master_profile_memory.md` and `data/resume.tex` once.
2. Map the candidate's real experience (Python 3.11+, FastAPI, Flask, PostgreSQL/SQL optimization, AWS ECS/SQS/S3/Lambda/RDS/CloudWatch, Okta OAuth 2.0/JWT, AWS Bedrock RAG, Cognizant multi-cloud platform) to the target role/company.
3. Keep the cheat sheet compact (under 3,500 chars so it fits cleanly in 1 Telegram message):
   - **30-Second Pitch** tailored to the role
   - **Top 3 Projects/Stories** to highlight
   - **Likely Technical Questions & Key Talking Points**
   - **1–2 Smart Questions to Ask the Interviewer**
4. Send the cheat sheet to Telegram via:
   `python scripts/tg_notify.py "<cheat_sheet>"`
