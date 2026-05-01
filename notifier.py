# ============================================================
#  notifier.py  –  WhatsApp alerts via CallMeBot free API
# ============================================================

import urllib.request
import urllib.parse
from datetime import datetime
from config import WHATSAPP_PHONE, WHATSAPP_API_KEY


def send_whatsapp(message: str):
    """Send a WhatsApp message via CallMeBot API."""
    if WHATSAPP_API_KEY == "YOUR_CALLMEBOT_API_KEY":
        print("[WhatsApp] API key not configured. Message would have been:")
        print(message)
        return

    encoded_msg = urllib.parse.quote(message)
    url = (
        f"https://api.callmebot.com/whatsapp.php"
        f"?phone={WHATSAPP_PHONE}"
        f"&text={encoded_msg}"
        f"&apikey={WHATSAPP_API_KEY}"
    )
    try:
        with urllib.request.urlopen(url, timeout=10) as resp:
            print(f"[WhatsApp] Message sent. Status: {resp.status}")
    except Exception as e:
        print(f"[WhatsApp] Failed to send message: {e}")


def notify_start():
    now = datetime.now().strftime("%d %b %Y, %I:%M %p")
    send_whatsapp(f"🤖 *Naukri Job Bot Started*\n📅 {now}\nSearching for relevant jobs...")


def notify_applied(job: dict, score: int):
    msg = (
        f"✅ *Applied to a Job!*\n"
        f"🏢 *{job.get('company', 'N/A')}*\n"
        f"💼 {job.get('title', 'N/A')}\n"
        f"📍 {job.get('location', 'N/A')}\n"
        f"💰 {job.get('salary', 'N/A')}\n"
        f"⭐ Relevance Score: {score}/100\n"
        f"🔗 {job.get('job_url', '')}"
    )
    send_whatsapp(msg)


def notify_daily_digest(applied: list, skipped_count: int):
    """Send end-of-run summary."""
    now = datetime.now().strftime("%d %b %Y")
    if not applied:
        msg = (
            f"📋 *Naukri Bot Daily Report – {now}*\n\n"
            f"No new relevant jobs found today.\n"
            f"Jobs skipped (low score): {skipped_count}\n\n"
            f"I'll check again tomorrow! 🔍"
        )
    else:
        lines = [f"📋 *Naukri Bot Daily Report – {now}*\n"]
        lines.append(f"✅ Applied to *{len(applied)} job(s)* today!\n")
        for i, job in enumerate(applied, 1):
            lines.append(
                f"{i}. *{job.get('company')}* – {job.get('title')}\n"
                f"   Score: {job.get('score')}/100 | {job.get('salary', 'Salary N/A')}"
            )
        lines.append(f"\n🚫 Skipped (low relevance): {skipped_count}")
        lines.append("Good luck Akanksha! 🍀")
        msg = "\n".join(lines)
    send_whatsapp(msg)


def notify_error(error_msg: str):
    send_whatsapp(f"⚠️ *Naukri Bot Error*\n{error_msg}\nPlease check the log file.")
