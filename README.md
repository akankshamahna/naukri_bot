# 🤖 Naukri Job Bot — Setup & Usage Guide

Automated daily job search and application bot for Naukri.com,
powered by Claude AI for relevance scoring.

---

## 📁 File Structure

```
naukri_bot/
├── main.py          ← Main orchestrator (run this)
├── naukri.py        ← Browser automation (Playwright)
├── scorer.py        ← Claude AI relevance scoring
├── notifier.py      ← WhatsApp notifications
├── database.py      ← SQLite job tracker
├── config.py        ← ⚙️ ALL your settings go here
├── requirements.txt ← Python dependencies
├── run_bot.bat      ← Windows double-click launcher
└── jobs.db          ← Auto-created: job tracking database
```

---

## 🚀 One-Time Setup (Do This First)

### Step 1 — Install Python
Download Python 3.10+ from https://python.org and install it.
✅ Check "Add Python to PATH" during installation.

### Step 2 — Install Dependencies
Open Command Prompt in the `naukri_bot` folder and run:
```
pip install -r requirements.txt
playwright install chromium
```

### Step 3 — Get Your FREE Groq API Key
1. Go to https://console.groq.com
2. Sign up for FREE (no credit card needed)
3. Click "API Keys" → "Create API Key" → paste it in `config.py`:
   ```python
   GROQ_API_KEY = "gsk_..."
   ```

### Step 4 — Setup WhatsApp Notifications (CallMeBot)
1. Save this number in your phone contacts: **+34 644 44 02 47** (name it "CallMeBot")
2. Send this WhatsApp message to that number:
   ```
   I allow callmebot to send me messages
   ```
3. You'll receive your API key via WhatsApp within a minute
4. Open `config.py` and update:
   ```python
   WHATSAPP_PHONE   = "+919987235788"   # Your number
   WHATSAPP_API_KEY = "123456"           # Key from CallMeBot
   ```

### Step 5 — Update Your Password in config.py
Since the password was shared, change your Naukri password first,
then update `config.py`:
```python
NAUKRI_PASSWORD = "YourNewPassword"
```

---

## ▶️ Running the Bot

### Option A — Run Once (manual, good for testing)
```
python main.py
```

### Option B — Run Daily on Schedule (recommended)
```
python main.py --schedule
```
This runs once immediately, then every day at 9:00 AM.

### Option C — Windows Double-Click
Just double-click `run_bot.bat` — it starts the scheduled mode.

---

## ⏰ Auto-Start on Windows Boot (Optional)

To make the bot start automatically when you turn on your PC:

1. Press `Win + R`, type `shell:startup`, press Enter
2. Create a shortcut to `run_bot.bat` in that folder
3. Done — bot will start with Windows every day

---

## 🔧 Customising Settings (config.py)

| Setting | What It Does |
|---------|-------------|
| `TARGET_ROLES` | Job titles to search for |
| `AUTO_APPLY_SCORE` | Score threshold to auto-apply (default: 70/100) |
| `RUN_HOUR / RUN_MINUTE` | What time the bot runs daily |
| `LOCATION` | City to search jobs in |
| `COVER_NOTE` | Your application cover message |

---

## 📊 Viewing Your Job Tracker

The bot saves every job to `jobs.db` (SQLite).
You can open it with:
- **DB Browser for SQLite** (free): https://sqlitebrowser.org/
- Or run this in Python:
  ```python
  import sqlite3
  conn = sqlite3.connect("jobs.db")
  for row in conn.execute("SELECT title, company, score, status FROM jobs ORDER BY seen_at DESC LIMIT 20"):
      print(row)
  ```

---

## ❓ Troubleshooting

| Problem | Fix |
|---------|-----|
| Login fails | Check credentials in config.py; update if Naukri password changed |
| No jobs found | Naukri may have updated their HTML — check selectors in naukri.py |
| WhatsApp not working | Re-do CallMeBot setup; ensure you messaged them first |
| API key error | Verify your Anthropic key at console.anthropic.com |
| Bot applies to wrong jobs | Increase `AUTO_APPLY_SCORE` in config.py (e.g., 80) |

---

## ⚠️ Important Notes

- The bot opens a real Chrome browser window so you can watch it work
- It adds random delays between actions to behave like a human
- Each job is saved to the database so it's never applied to twice
- Naukri may occasionally show CAPTCHAs — if this happens, the bot will pause and you can solve it manually
- Keep your PC/laptop on and connected to the internet when the scheduler is running
