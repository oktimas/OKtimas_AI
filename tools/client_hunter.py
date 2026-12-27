"""
OKTIMAS CLIENT HUNTER v1.0 — World-class client hunting agent
Pipeline: DISCOVER (Serper real job posts) → SCORE (LLM fit ranking)
          → PROPOSAL (personalized, per top job) → REPORT (+CRM save)

Command: "client hunting karo <skills>"
"""
import os
import re
import json
from datetime import datetime

import requests

from brain.universal_llm import universal_llm

OUT_DIR = os.path.join("output", "client_hunts")
CRM_FILE = os.path.join("output", "clients_crm.json")

PLATFORMS = {
    "upwork": "site:upwork.com/jobs {q}",
    "fiverr": "site:fiverr.com {q} buyer request OR brief",
    "linkedin": "site:linkedin.com/jobs {q}",
    "freelancer": "site:freelancer.com/projects {q}",
    "indeed": "site:indeed.com/jobs {q} remote",
}


def _serper(query, num=10):
    key = os.getenv("SERPER_API_KEY", "").strip()
    if not key:
        return []
    try:
        r = requests.post(
            "https://google.serper.dev/search",
            headers={"X-API-KEY": key, "Content-Type": "application/json"},
            json={"q": query, "num": num}, timeout=20)
        if r.status_code != 200:
            print(f"[Hunter] Serper HTTP {r.status_code}")
            return []
        out = []
        for item in r.json().get("organic", []):
            out.append({
                "title": item.get("title", "")[:150],
                "link": item.get("link", ""),
                "snippet": item.get("snippet", "")[:300],
            })
        return out
    except Exception as e:
        print(f"[Hunter] Serper error: {str(e)[:80]}")
        return []


def _ask_json(prompt):
    for _ in range(2):
        r = universal_llm.ask(prompt)
        if isinstance(r, dict):
            return r
    return None


def discover(skills, platforms=("upwork", "fiverr", "linkedin", "freelancer"),
             max_jobs=14):
    """Real job posts scrape karo — dedupe ke saath."""
    seen, jobs = set(), []
    for plat in platforms:
        tpl = PLATFORMS.get(plat)
        if not tpl:
            continue
        res = _serper(tpl.format(q=skills), num=8)
        print(f"[Hunter] {plat}: {len(res)} results")
        for j in res:
            key = j["link"].split("?")[0].rstrip("/")
            if key in seen or not j["link"]:
                continue
            seen.add(key)
            j["platform"] = plat
            jobs.append(j)
    return jobs[:max_jobs]


def score_jobs(skills, jobs):
    """LLM har job ko fit-score deta hai — best opportunities upar."""
    if not jobs:
        return []
    listing = "\n".join(
        f"{i+1}. [{j['platform']}] {j['title']}\n   {j['snippet']}\n   {j['link']}"
        for i, j in enumerate(jobs))
    prompt = f"""You are the world's best freelance client hunter.
A freelancer with these skills: {skills}

Below are {len(jobs)} real job posts. Score each 1-10 for fit
(skill match, budget signals, freshness, win-ability). Drop spam/dupes
(score 0).

JOB POSTS:
{listing}

Reply ONLY JSON:
{{"jobs": [{{"n": 1, "fit_score": 8, "reason": "1 line",
  "budget_guess": "$500-1500 or unknown"}}],
  "best_strategy": "1 line overall advice"}}"""
    r = _ask_json(prompt)
    scored = []
    by_n = {j.get("n"): j for j in (r or {}).get("jobs", [])}
    for i, j in enumerate(jobs, 1):
        s = by_n.get(i, {})
        try:
            fit = float(s.get("fit_score", 5))
        except (TypeError, ValueError):
            fit = 5.0
        scored.append({**j, "fit_score": fit,
                       "reason": s.get("reason", ""),
                       "budget_guess": s.get("budget_guess", "unknown")})
    scored.sort(key=lambda x: -x["fit_score"])
    return [j for j in scored if j["fit_score"] > 0]


def write_proposal(job, skills, tone="professional"):
    """Top jobs ke liye personalized winning proposal."""
    prompt = f"""You are the world's #1 freelance proposal writer with a 95% win rate.
Write a proposal for this job:

JOB: {job['title']}
DETAILS: {job['snippet']}
PLATFORM: {job['platform']}

FREELANCER SKILLS: {skills}

Rules:
- Personalized to THIS job (reference specific details from it)
- First 2 lines must hook the client (their problem, not us)
- Mention 1 relevant similar work + concrete plan (steps + timeline)
- Confident, warm, zero desperation, NO generic phrases like "I am the
  best fit"
- 150-200 words max, professional English

Reply ONLY JSON: {{"proposal": "..."}}"""
    r = _ask_json(prompt)
    return (r or {}).get("proposal", "")


def hunt(skills, budget_min=0, max_proposals=3):
    """Full pipeline — ranked report + ready proposals."""
    os.makedirs(OUT_DIR, exist_ok=True)
    print(f"[Hunter] 🎯 Hunting clients for: {skills}")

    jobs = discover(skills)
    if not jobs:
        return ("❌ Koi job posts nahi mile — Serper key check karo ya "
                "different skills try karo")
    scored = score_jobs(skills, jobs)
    top = scored[:max_proposals]
    print(f"[Hunter] {len(scored)} scored | Top {len(top)} par proposals likh raha hoon...")

    for t in top:
        t["proposal"] = write_proposal(t, skills)

    # CRM save
    try:
        crm = json.load(open(CRM_FILE, encoding="utf-8")) \
            if os.path.exists(CRM_FILE) else []
    except Exception:
        crm = []
    for t in top:
        crm.append({"date": datetime.now().isoformat(), "title": t["title"],
                    "link": t["link"], "platform": t["platform"],
                    "fit_score": t["fit_score"],
                    "budget_guess": t["budget_guess"]})
    with open(CRM_FILE, "w", encoding="utf-8") as f:
        json.dump(crm, f, ensure_ascii=False, indent=1)

    # Hunt report file
    report_path = os.path.join(
        OUT_DIR, f"hunt_{datetime.now().strftime('%Y%m%d_%H%M')}.json")
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump({"skills": skills, "jobs": scored,
                   "time": datetime.now().isoformat()}, f,
                  ensure_ascii=False, indent=1)

    lines = [f"🎯 CLIENT HUNT REPORT — {skills}",
             f"📊 {len(scored)} jobs scored | Report: {report_path}", ""]
    for i, t in enumerate(top, 1):
        lines.append(f"#{i} [{t['fit_score']:.0f}/10] {t['title']}")
        lines.append(f"   💰 {t['budget_guess']} | {t['reason'][:100]}")
        lines.append(f"   🔗 {t['link']}")
        if t.get("proposal"):
            lines.append("   📝 READY PROPOSAL:")
            for ln in t["proposal"].split("\n"):
                lines.append(f"      {ln}")
        lines.append("")
    lines.append(f"🧠 Strategy: {score_jobs and ''}"
                 f"{(scored[0].get('reason') or '')[:100]}")
    return "\n".join(lines)


def hunt_command(text):
    """Router: 'client hunting karo <skills>'"""
    t = text.strip()
    low = t.lower()
    m = re.search(r"client\s*hunt\w*\s*(?:karo|krwao|do|start)?\s*(.*)", low)
    if m and low.startswith(("client", "clients")):
        skills = t[len(t) - len(m.group(1)):] if m.group(1) else \
            "AI chatbot development, Python automation, web development"
        return hunt(skills)
    return None
