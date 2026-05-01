# ============================================================
#  main.py  –  Naukri Job Bot Orchestrator
#  Run manually:   python main.py
#  Run on schedule: python main.py --schedule
# ============================================================

import sys
import time
import schedule
import traceback
from datetime import datetime

from config import TARGET_ROLES, RUN_HOUR, RUN_MINUTE
from database import init_db, is_seen, save_job, mark_applied, mark_skipped, log_run, get_summary
from scorer import score_job, should_apply
from naukri import NaukriBot
from notifier import notify_start, notify_applied, notify_daily_digest, notify_error


def run_bot():
    """Main bot run — login, search, score, apply, notify."""
    print(f"\n{'='*60}")
    print(f"  Naukri Job Bot  |  {datetime.now().strftime('%d %b %Y %I:%M %p')}")
    print(f"{'='*60}\n")

    init_db()
    notify_start()

    all_jobs      = []
    applied_jobs  = []
    skipped_count = 0

    try:
        with NaukriBot(headless=False) as bot:

            # Step 1 — Login
            if not bot.login():
                notify_error("Login failed. Please check credentials in config.py")
                log_run(0, 0, 0, "error", "Login failed")
                return

            # Step 2 — Search all target roles
            seen_job_ids = set()
            for role in TARGET_ROLES:
                jobs = bot.search_jobs(role)
                for job in jobs:
                    jid = job.get("job_id", "")
                    if jid and jid not in seen_job_ids:
                        seen_job_ids.add(jid)
                        all_jobs.append(job)

            print(f"\n[Bot] Total unique jobs found: {len(all_jobs)}")

            # Step 3 — Score & Apply
            for job in all_jobs:
                job_id = job.get("job_id", "")

                # Skip if already processed in a previous run
                if is_seen(job_id):
                    print(f"[Bot] Already seen: {job.get('title')} @ {job.get('company')} — skipping")
                    continue

                # Fetch full JD for better scoring
                print(f"\n[Bot] Processing: {job.get('title')} @ {job.get('company')}")
                job["jd_full"] = bot.fetch_jd(job)

                # Score with Claude AI
                result = score_job(job)
                job["score"]  = result.get("score", 0)
                job["status"] = "pending"

                print(f"  Score: {job['score']}/100 | {result.get('summary', '')}")
                for reason in result.get("reasons", []):
                    print(f"  • {reason}")

                # Save to DB
                save_job(job)

                # Decide: apply or skip
                if should_apply(job["score"]):
                    success = bot.apply_to_job(job)
                    if success:
                        mark_applied(job_id)
                        job["status"] = "applied"
                        applied_jobs.append(job)
                        notify_applied(job, job["score"])
                        time.sleep(3)  # Brief pause between applications
                    else:
                        mark_skipped(job_id)
                        skipped_count += 1
                else:
                    mark_skipped(job_id)
                    skipped_count += 1
                    print(f"  → Skipped (score too low)")

    except Exception as e:
        err = traceback.format_exc()
        print(f"[Bot] Unexpected error:\n{err}")
        notify_error(str(e))
        log_run(len(all_jobs), len(all_jobs), len(applied_jobs), "error", str(e))
        return

    # Step 4 — Daily digest
    notify_daily_digest(applied_jobs, skipped_count)
    log_run(len(all_jobs), len(all_jobs), len(applied_jobs), "success")

    stats = get_summary()
    print(f"\n{'='*60}")
    print(f"  Run Complete!")
    print(f"  Applied today : {len(applied_jobs)}")
    print(f"  Skipped today : {skipped_count}")
    print(f"  All-time total: {stats['total_seen']} seen | {stats['applied']} applied")
    print(f"{'='*60}\n")


def run_scheduled():
    """Run on a daily schedule."""
    print(f"[Scheduler] Bot will run daily at {RUN_HOUR:02d}:{RUN_MINUTE:02d}")
    print("[Scheduler] Running once immediately on startup...\n")
    run_bot()

    schedule.every().day.at(f"{RUN_HOUR:02d}:{RUN_MINUTE:02d}").do(run_bot)

    while True:
        schedule.run_pending()
        time.sleep(60)


if __name__ == "__main__":
    if "--schedule" in sys.argv:
        run_scheduled()
    else:
        run_bot()
