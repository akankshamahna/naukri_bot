# ============================================================
#  naukri.py  –  Playwright automation for Naukri.com
# ============================================================

import time
import random
from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout
from config import (
    NAUKRI_EMAIL, NAUKRI_PASSWORD, TARGET_ROLES,
    LOCATION, COVER_NOTE, NOTICE_PERIOD, CURRENT_CTC, EXPECTED_CTC
)


NAUKRI_HOME    = "https://www.naukri.com"
NAUKRI_LOGIN   = "https://www.naukri.com/nlogin/login"


def _human_delay(min_s=1.0, max_s=2.5):
    """Random delay to mimic human behaviour."""
    time.sleep(random.uniform(min_s, max_s))


class NaukriBot:
    def __init__(self, headless=False):
        self.headless  = headless
        self.pw        = None
        self.browser   = None
        self.page      = None
        self.logged_in = False

    # ----------------------------------------------------------
    #  Browser lifecycle
    # ----------------------------------------------------------
    def start(self):
        self.pw      = sync_playwright().start()
        self.browser = self.pw.chromium.launch(
            headless=self.headless,
            args=["--start-maximized"]
        )
        ctx = self.browser.new_context(
            viewport={"width": 1366, "height": 768},
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/124.0.0.0 Safari/537.36"
            )
        )
        self.page = ctx.new_page()
        print("[Browser] Started.")

    def stop(self):
        if self.browser:
            self.browser.close()
        if self.pw:
            self.pw.stop()
        print("[Browser] Closed.")

    # ----------------------------------------------------------
    #  Login
    # ----------------------------------------------------------
    def login(self) -> bool:
        print("[Naukri] Logging in...")
        try:
            self.page.goto(NAUKRI_LOGIN, wait_until="domcontentloaded", timeout=30000)
            _human_delay()

            # Fill email
            self.page.fill("input[placeholder='Enter your active Email ID / Username']", NAUKRI_EMAIL)
            _human_delay(0.5, 1.0)

            # Fill password
            self.page.fill("input[placeholder='Enter your password']", NAUKRI_PASSWORD)
            _human_delay(0.5, 1.0)

            # Click login button
            self.page.click("button[type='submit']")
            self.page.wait_for_load_state("networkidle", timeout=15000)
            _human_delay(2, 3)

            # Verify login success
            if "nlogin" not in self.page.url:
                print("[Naukri] Login successful.")
                self.logged_in = True
                return True
            else:
                print("[Naukri] Login failed — still on login page.")
                return False

        except Exception as e:
            print(f"[Naukri] Login error: {e}")
            return False

    # ----------------------------------------------------------
    #  Search jobs
    # ----------------------------------------------------------
    def search_jobs(self, role: str) -> list:
        """Search Naukri for a given role and return list of job dicts."""
        print(f"[Naukri] Searching: '{role}' in {LOCATION}...")
        jobs = []

        try:
            # Build search URL
            role_encoded = role.replace(" ", "%20")
            url = f"{NAUKRI_HOME}/{role.lower().replace(' ', '-')}-jobs-in-{LOCATION.lower()}?experience=15"
            self.page.goto(url, wait_until="domcontentloaded", timeout=30000)
            _human_delay(2, 3)

            # Try alternate URL format if needed
            if "no jobs" in self.page.content().lower() or self.page.locator(".jobTuple").count() == 0:
                url2 = f"{NAUKRI_HOME}/jobs?q={role_encoded}&l={LOCATION}&experience=15"
                self.page.goto(url2, wait_until="domcontentloaded", timeout=30000)
                _human_delay(2, 3)

            # Scrape job cards
            cards = self.page.locator("article.jobTuple, div.jobTuple, .job-tuple-wrapper").all()
            print(f"[Naukri] Found {len(cards)} listings for '{role}'")

            for card in cards[:15]:  # Max 15 per role to keep it manageable
                try:
                    job = self._parse_card(card)
                    if job:
                        jobs.append(job)
                except Exception as e:
                    print(f"[Naukri] Card parse error: {e}")
                    continue

        except Exception as e:
            print(f"[Naukri] Search error for '{role}': {e}")

        return jobs

    def _parse_card(self, card) -> dict:
        """Extract job details from a listing card."""
        def safe_text(selector):
            try:
                el = card.locator(selector).first
                return el.inner_text().strip() if el.count() > 0 else ""
            except Exception:
                return ""

        title_el = card.locator("a.title, a.jobTitle, .job-title a").first
        title    = title_el.inner_text().strip() if title_el.count() > 0 else ""
        job_url  = title_el.get_attribute("href") if title_el.count() > 0 else ""

        if not title:
            return None

        # Extract job ID from URL
        job_id = ""
        if job_url:
            parts = job_url.rstrip("/").split("/")
            job_id = parts[-1] if parts else ""
            if not job_url.startswith("http"):
                job_url = NAUKRI_HOME + job_url

        return {
            "job_id"    : job_id or title[:30],
            "title"     : title,
            "company"   : safe_text(".comp-name, .companyName, .company-name"),
            "location"  : safe_text(".locWdth, .location, .job-location"),
            "salary"    : safe_text(".salary, .sal, .job-salary"),
            "experience": safe_text(".experience, .exp, .job-experience"),
            "jd_snippet": safe_text(".job-description, .job-desc, .jd-desc"),
            "job_url"   : job_url,
            "jd_full"   : "",   # Populated by fetch_jd()
        }

    # ----------------------------------------------------------
    #  Fetch full JD
    # ----------------------------------------------------------
    def fetch_jd(self, job: dict) -> str:
        """Open the job page and extract the full job description."""
        if not job.get("job_url"):
            return job.get("jd_snippet", "")
        try:
            self.page.goto(job["job_url"], wait_until="domcontentloaded", timeout=20000)
            _human_delay(1.5, 2.5)
            jd = ""
            for sel in [".job-desc", ".jd-desc", "#job-desc", ".description", "section.description"]:
                el = self.page.locator(sel).first
                if el.count() > 0:
                    jd = el.inner_text().strip()
                    break
            return jd or job.get("jd_snippet", "")
        except Exception as e:
            print(f"[Naukri] Could not fetch JD for {job.get('title')}: {e}")
            return job.get("jd_snippet", "")

    # ----------------------------------------------------------
    #  Apply
    # ----------------------------------------------------------
    def apply_to_job(self, job: dict) -> bool:
        """Navigate to a job and click Apply. Returns True on success."""
        print(f"[Naukri] Applying to: {job.get('title')} @ {job.get('company')}")
        try:
            if self.page.url != job.get("job_url", ""):
                self.page.goto(job["job_url"], wait_until="domcontentloaded", timeout=20000)
                _human_delay(2, 3)

            # Look for Apply button
            apply_btn = None
            for sel in [
                "button:has-text('Apply')",
                "a:has-text('Apply')",
                ".apply-button",
                "#apply-button",
                "button.apply",
            ]:
                btn = self.page.locator(sel).first
                if btn.count() > 0:
                    apply_btn = btn
                    break

            if not apply_btn:
                print(f"[Naukri] No Apply button found for {job.get('title')}")
                return False

            apply_btn.click()
            _human_delay(2, 3)

            # Handle "Already Applied" modal
            if self.page.locator("text=Already Applied").count() > 0:
                print("[Naukri] Already applied to this job previously.")
                return False

            # Handle cover letter / notice period popups
            self._fill_apply_modal()

            # Final submit
            for sel in ["button:has-text('Submit')", "button:has-text('Apply')", "button[type='submit']"]:
                btn = self.page.locator(sel).first
                if btn.count() > 0:
                    btn.click()
                    _human_delay(2, 3)
                    break

            print(f"[Naukri] ✅ Applied to {job.get('title')} @ {job.get('company')}")
            return True

        except Exception as e:
            print(f"[Naukri] Apply error for {job.get('title')}: {e}")
            return False

    def _fill_apply_modal(self):
        """Fill in any popup/modal fields during application."""
        try:
            # Cover letter / message field
            for sel in ["textarea[placeholder*='cover']", "textarea.coverLetter", "#coverLetter"]:
                el = self.page.locator(sel).first
                if el.count() > 0:
                    el.fill(COVER_NOTE)
                    _human_delay(0.5, 1)
                    break

            # Notice period dropdown
            for sel in ["select[name*='notice']", "select#noticePeriod"]:
                el = self.page.locator(sel).first
                if el.count() > 0:
                    el.select_option(label=NOTICE_PERIOD)
                    _human_delay(0.5, 1)
                    break

            # Current CTC
            for sel in ["input[name*='currentCTC']", "input#currentCTC"]:
                el = self.page.locator(sel).first
                if el.count() > 0:
                    el.fill(str(CURRENT_CTC))
                    _human_delay(0.3, 0.7)
                    break

            # Expected CTC
            for sel in ["input[name*='expectedCTC']", "input#expectedCTC"]:
                el = self.page.locator(sel).first
                if el.count() > 0:
                    el.fill(str(EXPECTED_CTC))
                    _human_delay(0.3, 0.7)
                    break

        except Exception as e:
            print(f"[Naukri] Modal fill warning: {e}")

    # ----------------------------------------------------------
    #  Context manager support
    # ----------------------------------------------------------
    def __enter__(self):
        self.start()
        return self

    def __exit__(self, *args):
        self.stop()
