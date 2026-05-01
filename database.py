# ============================================================
#  database.py  –  SQLite tracker for jobs seen & applied
# ============================================================

import sqlite3
from datetime import datetime
from config import DB_PATH


def get_conn():
    return sqlite3.connect(DB_PATH)


def init_db():
    """Create tables if they don't exist."""
    with get_conn() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS jobs (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                job_id          TEXT UNIQUE,          -- Naukri's internal job ID
                title           TEXT,
                company         TEXT,
                location        TEXT,
                salary          TEXT,
                experience      TEXT,
                score           INTEGER,              -- AI relevance score (0-100)
                status          TEXT,                 -- 'applied' | 'skipped' | 'pending'
                applied_at      TEXT,
                seen_at         TEXT,
                job_url         TEXT,
                jd_snippet      TEXT                  -- First 500 chars of JD
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS run_log (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                run_at      TEXT,
                jobs_found  INTEGER,
                jobs_scored INTEGER,
                jobs_applied INTEGER,
                status      TEXT,
                notes       TEXT
            )
        """)
        conn.commit()
    print("[DB] Initialized.")


def is_seen(job_id: str) -> bool:
    """Return True if we've already processed this job."""
    with get_conn() as conn:
        row = conn.execute(
            "SELECT id FROM jobs WHERE job_id = ?", (job_id,)
        ).fetchone()
    return row is not None


def save_job(job: dict):
    """Insert or ignore a job record."""
    with get_conn() as conn:
        conn.execute("""
            INSERT OR IGNORE INTO jobs
              (job_id, title, company, location, salary, experience,
               score, status, seen_at, job_url, jd_snippet)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            job.get("job_id"),
            job.get("title"),
            job.get("company"),
            job.get("location"),
            job.get("salary"),
            job.get("experience"),
            job.get("score", 0),
            job.get("status", "pending"),
            datetime.now().isoformat(),
            job.get("job_url"),
            job.get("jd_snippet", "")[:500],
        ))
        conn.commit()


def mark_applied(job_id: str):
    with get_conn() as conn:
        conn.execute(
            "UPDATE jobs SET status='applied', applied_at=? WHERE job_id=?",
            (datetime.now().isoformat(), job_id)
        )
        conn.commit()


def mark_skipped(job_id: str):
    with get_conn() as conn:
        conn.execute(
            "UPDATE jobs SET status='skipped' WHERE job_id=?", (job_id,)
        )
        conn.commit()


def log_run(jobs_found, jobs_scored, jobs_applied, status="success", notes=""):
    with get_conn() as conn:
        conn.execute("""
            INSERT INTO run_log (run_at, jobs_found, jobs_scored, jobs_applied, status, notes)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (datetime.now().isoformat(), jobs_found, jobs_scored, jobs_applied, status, notes))
        conn.commit()


def get_summary():
    """Return a quick stats dict."""
    with get_conn() as conn:
        total   = conn.execute("SELECT COUNT(*) FROM jobs").fetchone()[0]
        applied = conn.execute("SELECT COUNT(*) FROM jobs WHERE status='applied'").fetchone()[0]
        skipped = conn.execute("SELECT COUNT(*) FROM jobs WHERE status='skipped'").fetchone()[0]
    return {"total_seen": total, "applied": applied, "skipped": skipped}
