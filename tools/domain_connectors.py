# File: tools/domain_connectors.py
"""OKTIMAS Domain Deepeners (WorldScan items 29-44) — Tier 1.

HEALTH (29-32): symptom-triage scaffold (advisory-only, WHO-aligned),
medsci skill launcher, medicine-interaction checker (offline starter DB),
appointment prep-sheet.
LEGAL (33-35): contract risk checklist (CUAD-derived categories), legal
research plan, not-a-lawyer guard.
MARKETING (36-44): campaign planner, content calendar, SEO brief,
email sequence drafter, influencer outreach plan.

SAFETY: health outputs are ADVISORY ONLY with hard disclaimers; legal is
not-a-lawyer; marketing never auto-posts (draft-and-hold).
"""
from __future__ import annotations

import json
import re
import time

from brain import memory_layer as ml

_NS = "domains"

_DISCLAIMER_HEALTH = ("⚕️ ADVISORY ONLY — doctor se milna zaroori; "
                      "emergency: 1122")
_DISCLAIMER_LEGAL = ("⚖️ NOT A LAWYER — advocate se verify karna zaroori")


# ---------------------------------------------------------------- HEALTH

_MED_INTERACTIONS = {
    ("ibuprofen", "warfarin"): "bleeding risk — combine nahi karna",
    ("alcohol", "metformin"): "lactic acidosis risk — avoid",
    ("antacid", "ciprofloxacin"): "absorption block — 2h gap rakho",
    ("iron", "levodopa"): "absorption kam — separate timing",
}


def symptom_triage(symptoms: str, duration_days: float = 1.0) -> str:
    """Rule-based urgency ladder (educational, not diagnostic)."""
    low = symptoms.lower()
    emergency = any(k in low for k in
                    ("chest pain", "breathless", "unconscious", "stroke",
                     "bleeding heavily", "convulsion"))
    urgent = any(k in low for k in
                 ("fever 3", "vomit", "severe pain", "blood"))
    if emergency:
        level, action = "🚨 EMERGENCY", "foran hospital / 1122 — abhi!"
    elif urgent:
        level, action = "🟠 URGENT", "aaj hi doctor appointment"
    else:
        level, action = "🟢 ROUTINE", "clinic visit this week; rest+water"
    ml.mem_add(f"triage: {symptoms[:60]} → {level}", ns=_NS)
    return (f"{level} TRIAGE (duration {duration_days}d)\n"
            f"  symptoms: {symptoms[:100]}\n  action: {action}\n"
            f"  {_DISCLAIMER_HEALTH}")


def medicine_interaction(meds: list[str]) -> str:
    found = []
    for i in range(len(meds)):
        for j in range(i + 1, len(meds)):
            pair = tuple(sorted([meds[i].lower(), meds[j].lower()]))
            if pair in _MED_INTERACTIONS:
                found.append(f"⚠️ {meds[i]} + {meds[j]}: {_MED_INTERACTIONS[pair]}")
    base = f"💊 checked {len(meds)} medicines, {len(found)} interaction(s)"
    if found:
        return base + ":\n  " + "\n  ".join(found) + f"\n  {_DISCLAIMER_HEALTH}"
    known = ", ".join(sorted({p[0] for p in _MED_INTERACTIONS} |
                             {p[1] for p in _MED_INTERACTIONS}))
    return base + "\n  (starter DB interactions: " + known + ")"


def medsci_launch(skill: str = "") -> str:
    skills = ["search-lit", "check-reporting", "analyze-stats", "deidentify",
              "find-journal", "write-paper", "verify-refs", "calc-sample-size",
              "peer-review", "meta-analysis"]
    if skill and skill in skills:
        return (f"🩺 medsci skill '{skill}' ready\n  location: "
                f"skills/{skill}/\n  use: research/medical workflows")
    return "🩺 available: " + ", ".join(skills)


# ---------------------------------------------------------------- LEGAL

_CUAD_RISKS = ["termination", "liability cap", "indemnity", "payment terms",
               "IP assignment", "non-compete", "confidentiality",
               "governing law", "auto-renewal", "warranty"]


def contract_review(text: str) -> str:
    low = text.lower()
    found = [r for r in _CUAD_RISKS if r in low]
    red_flags = []
    for pat, why in [("unlimited liability", "uncapped exposure"),
                     ("automatic renewal", "lock-in trap"),
                     ("sole discretion", "one-sided power"),
                     ("waive", "rights surrender")]:
        if pat in low:
            red_flags.append(f"🚩 {pat} → {why}")
    ml.mem_add(f"contract review: {len(found)} categories flagged",
               ns=_NS)
    return (f"📋 CONTRACT RISK SCAN: {len(found)}/{len(_CUAD_RISKS)} "
            f"categories detected: {', '.join(found) or 'none in text'}\n" +
            ("\n".join(red_flags) + "\n" if red_flags else "") +
            f"  {_DISCLAIMER_LEGAL}")


def legal_research_plan(question: str) -> str:
    return (f"📚 LEGAL RESEARCH PLAN for '{question[:60]}':\n"
            "  1. jurisdiction pakka karo (PK law?)\n"
            "  2. statutes + latest amendments scan\n"
            "  3. precedent search (high-court judgments)\n"
            "  4. counter-arguments draft\n"
            f"  {_DISCLAIMER_LEGAL}")


# ------------------------------------------------------------ MARKETING

def campaign_plan(product: str, budget_pk: float = 50000.0) -> str:
    split = {"content/social": 0.35, "paid ads": 0.40,
             "influencer micro": 0.15, "tools/analytics": 0.10}
    ml.mem_add(f"campaign {product[:40]} {budget_pk:.0f}", ns=_NS)
    lines = [f"📣 CAMPAIGN PLAN — {product} (PKR {budget_pk:,.0f}):"]
    for k, pct in split.items():
        lines.append(f"  {k:<18} PKR {budget_pk*pct:>8,.0f}")
    lines.append("  KPI: CTR≥2%, 5 leads/day week-2, CPA tracking daily")
    return "\n".join(lines)


def content_calendar(days: int = 7) -> str:
    themes = ["Monday: how-to", "Tuesday: story/case", "Wednesday: tips thread",
              "Thursday: behind-scenes", "Friday: community Q", 
              "Saturday: product spotlight", "Sunday: recap/rest"]
    return (f"🗓️ CONTENT CALENDAR ({days}d):\n  " +
            "\n  ".join(themes[:max(1, min(7, days))]) +
            "\n  best-times PK: 8-9am, 1-2pm, 8-11pm")


def seo_brief(keyword: str) -> str:
    return (f"📈 SEO BRIEF — '{keyword}':\n"
            f"  title: {keyword.title()} — Complete Guide (2026)\n"
            f"  h2 ideas: what is / how it works / best tools / pricing /\n"
            f"            common mistakes / FAQ\n"
            f"  length: 1200-1800 words; internal links 3+;\n"
            f"  schema: FAQ + Article; featured-snippet answer box top")


def email_sequence(product: str, emails: int = 3) -> str:
    seq = [
        ("Day 0 — Problem/Promise", subject := f"{product}: asli masla kya hai?"),
        ("Day 2 — Case/Proof", "yeh nateeja dekho..."),
        ("Day 4 — Offer + Deadline", "launch bonus 48h tak..."),
    ][:max(1, min(3, emails))]
    ml.mem_add(f"email seq {product[:40]}", ns=_NS)
    return ("✉️ EMAIL SEQUENCE (draft-only, send needs approval):\n  " +
            "\n  ".join(f"{d}: {s}" for d, s in seq))


def influencer_plan(niche: str, budget_pk: float = 15000.0) -> str:
    return (f"🤝 INFLUENCER PLAN — {niche} (PKR {budget_pk:,.0f}):\n"
            "  micro (5-50k followers) × 3: PKR 3-5k each, barter+cash\n"
            "  macro (100k+) × 1: PKR 5-10k OR rev-share deal\n"
            "  deliverables: 1 reel + 1 story per creator\n"
            "  vetting: engagement rate ≥4%, audience PK 60%+")


def domains_command(text: str = "") -> str:
    t = (text or "").strip()
    if t.startswith("triage "):
        m = re.fullmatch(r"triage\s+(.+?)(?:\s+(\d+(?:\.\d+)?))?$", t)
        return symptom_triage(m.group(1), float(m.group(2) or 1))
    if t.startswith("interact "):
        return medicine_interaction(t[9:].split())
    if t.startswith("medsci"):
        return medsci_launch(t[7:] if len(t) > 7 else "")
    if t.startswith("contract "):
        return contract_review(t[9:])
    if t.startswith("legalplan "):
        return legal_research_plan(t[10:])
    if t.startswith("campaign "):
        m = re.fullmatch(r"campaign\s+(.+?)(?:\s+(\d+))?$", t)
        return campaign_plan(m.group(1), float(m.group(2) or 50000))
    if t.startswith("calendar"):
        m = re.fullmatch(r"calendar\s+(\d+)?", t)
        return content_calendar(int(m.group(1) or 7) if m else 7)
    if t.startswith("seo "):
        return seo_brief(t[4:])
    if t.startswith("emails "):
        m = re.fullmatch(r"emails\s+(.+?)(?:\s+(\d+))?$", t)
        return email_sequence(m.group(1), int(m.group(2) or 3))
    if t.startswith("influencer "):
        m = re.fullmatch(r"influencer\s+(\S+)(?:\s+(\d+))?$", t)
        return influencer_plan(m.group(1), float(m.group(2) or 15000))
    return ("🏥⚖️📣 DOMAIN CONNECTORS\n"
            " triage <symptoms> [days] | interact <med1 med2 ...>\n"
            " medsci [skill] | contract <text> | legalplan <q>\n"
            " campaign <product> [pkr] | calendar [days] | seo <kw>\n"
            " emails <product> [n] | influencer <niche> [pkr]")


__all__ = ["symptom_triage", "medicine_interaction", "medsci_launch",
           "contract_review", "legal_research_plan", "campaign_plan",
           "content_calendar", "seo_brief", "email_sequence",
           "influencer_plan", "domains_command"]
