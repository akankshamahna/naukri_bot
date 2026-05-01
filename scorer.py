# ============================================================
#  scorer.py  –  Uses Groq FREE API to score job relevance
#  Model: llama3-8b-8192 (free, fast, no credit card needed)
#  Sign up at: https://console.groq.com
# ============================================================

import json
import urllib.request
import urllib.error
from config import GROQ_API_KEY, PROFILE_SUMMARY, AUTO_APPLY_SCORE


GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL   = "llama3-8b-8192"   # Free model on Groq


def score_job(job: dict) -> dict:
    """
    Send job description to Groq (Llama3) and get back:
      - score (0–100)
      - reasons (list of bullet points)
      - recommendation ('apply' | 'skip')
      - summary (one line)
    """
    jd_text = f"""
Job Title    : {job.get('title')}
Company      : {job.get('company')}
Location     : {job.get('location')}
Salary       : {job.get('salary', 'Not mentioned')}
Experience   : {job.get('experience', 'Not mentioned')}

Job Description:
{job.get('jd_full', job.get('jd_snippet', 'No description available'))}
"""

    prompt = f"""You are a career advisor helping a senior QA professional find the right job.

CANDIDATE PROFILE:
{PROFILE_SUMMARY}

JOB LISTING:
{jd_text}

Score this job's relevance to the candidate on a scale of 0 to 100 based on:
1. Role alignment (QA leadership, automation, AI transformation)
2. Domain fit (BFSI / fintech preferred)
3. Seniority match (17 years experience, currently Senior Manager)
4. Skills match (Python, Selenium, Playwright, CI/CD, AI tools)
5. Location (Mumbai preferred, remote/hybrid acceptable)

Respond ONLY with valid JSON. No markdown, no explanation, no extra text. Exactly this format:
{{
  "score": <number 0-100>,
  "reasons": ["reason 1", "reason 2", "reason 3"],
  "recommendation": "apply",
  "summary": "One sentence summary of fit"
}}"""

    payload = json.dumps({
        "model"      : GROQ_MODEL,
        "messages"   : [{"role": "user", "content": prompt}],
        "max_tokens" : 500,
        "temperature": 0.2,
    }).encode("utf-8")

    req = urllib.request.Request(
        GROQ_API_URL,
        data=payload,
        headers={
            "Content-Type" : "application/json",
            "Authorization": f"Bearer {GROQ_API_KEY}",
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data    = json.loads(resp.read().decode("utf-8"))
            content = data["choices"][0]["message"]["content"].strip()

            # Strip markdown fences if Groq wraps in ```json ... ```
            if "```" in content:
                content = content.split("```")[1]
                if content.startswith("json"):
                    content = content[4:]
            content = content.strip()

            result          = json.loads(content)
            result["score"] = int(result.get("score", 0))
            return result

    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8")
        print(f"[Scorer] Groq HTTP error {e.code}: {body}")
    except Exception as e:
        print(f"[Scorer] Error scoring '{job.get('title')}': {e}")

    # Fallback — return neutral result so bot doesn't crash
    return {
        "score"         : 0,
        "reasons"       : ["Scoring failed — API error"],
        "recommendation": "skip",
        "summary"       : "Could not score this job."
    }


def should_apply(score: int) -> bool:
    return score >= AUTO_APPLY_SCORE
