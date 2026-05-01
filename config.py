# ============================================================
#  config.py  –  All settings for Naukri Job Bot
#  Edit this file to update your preferences
# ============================================================

# ---------- Naukri Credentials ----------
NAUKRI_EMAIL    = "akankshamahna@gmail.com"
NAUKRI_PASSWORD = "Naukri@123"   # Change this after first run!

# ---------- Groq API Key (FREE) ----------
# 1. Go to https://console.groq.com
# 2. Sign up for free (no credit card needed)
# 3. Click "API Keys" -> "Create API Key"
# 4. Paste it below
GROQ_API_KEY = "YOUR_GROQ_API_KEY_HERE"

# ---------- WhatsApp Notification (via CallMeBot) ----------
# Setup: https://www.callmebot.com/blog/free-api-whatsapp-messages/
# 1. Add +34 644 44 02 47 to your contacts as "CallMeBot"
# 2. Send this WhatsApp message to that number: "I allow callmebot to send me messages"
# 3. You'll receive your API key via WhatsApp
WHATSAPP_PHONE   = "+919987235788"   # Your number with country code
WHATSAPP_API_KEY = "YOUR_CALLMEBOT_API_KEY"   # From CallMeBot setup

# ---------- Job Search Preferences ----------
TARGET_ROLES = [
    "QA Manager",
    "Senior QA Manager",
    "AI Transformation Lead",
    "AI Transformation Engineer",
    "Test Architect",
    "Engineering Manager QA",
]

LOCATION        = "Mumbai"
EXPERIENCE_YEARS = 17          # Your total experience
MIN_SALARY_LPA  = 35           # Minimum salary to consider (LPA)
EXPECTED_CTC    = 45           # Your expected CTC (LPA) — used in forms
CURRENT_CTC     = 45           # Used if application asks
NOTICE_PERIOD   = "30 days"

# ---------- Scoring Thresholds ----------
# Jobs scoring >= this will be auto-applied
AUTO_APPLY_SCORE = 70          # out of 100

# ---------- Database ----------
DB_PATH = "jobs.db"            # SQLite DB to track applied jobs

# ---------- Scheduling ----------
# Script will run daily at this time (24hr format)
RUN_HOUR   = 9
RUN_MINUTE = 0

# ---------- Cover Note ----------
COVER_NOTE = """I am a Quality Engineering Leader with 17+ years of experience driving QA transformation, automation strategy, and AI-assisted engineering across BFSI domains including Wealth Management, Banking, Payments, and Investment Banking. Currently serving as Senior Manager – Quality Engineering at Morgan Stanley, I have led cross-functional teams, built scalable automation frameworks, and am actively driving AI transformation using tools like GitHub Copilot, Claude/Sonnet, and MCP-based solutions. I bring a strong blend of technical depth and leadership, and I am now seeking opportunities where I can contribute as a QA/Test Leader or AI Transformation Engineer. I am available to join within 30 days."""

# ---------- Your Profile Summary (used for AI scoring) ----------
PROFILE_SUMMARY = """
Name: Akanksha Dwivedi
Current Role: Senior Manager – Quality Engineering / AI Transformation at Morgan Stanley (Dec 2018 – Present)
Total Experience: 17+ years
Location: Mumbai

Core Skills:
- AI Transformation: GitHub Copilot, Claude/Sonnet, ChatGPT, MCP-based solutions, Playwright MCP, Atlassian MCP
- Test Automation: Selenium (Java), Playwright, BDD/Cucumber, Regression Automation, UI Automation
- API & Performance: Postman, REST API, Rest Assured, JMeter
- Programming: Python, Java, SQL
- CI/CD: TeamCity, Continuous Testing, Release Governance
- Leadership: QA Strategy, Stakeholder Management, Team Leadership (15+ members), Release Readiness

Domain: Wealth Management, Banking, Payments, Investment Banking, Insurance, Mortgages

Previous Employers: L&T Infotech (Test Lead), Oracle OFSS (Quality Analyst), Cognizant, 3i Infotech
Certifications: ISTQB, NCFM
Education: B.Tech Biotechnology (Gold Medalist)

Awards: Global Technology Award (2023), Emerging Leadership Award (2025)
"""
