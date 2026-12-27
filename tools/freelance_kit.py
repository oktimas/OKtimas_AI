# File: tools/freelance_kit.py
"""OKTIMAS Freelance Ready-Pack (WorldScan items 1-6) — Tier 1.

Kid-safe, parent-approval aware (Hassan is 13-14). No real account creation,
no payment flows, no PII storage. Pure offline calculators + gig-text
generators + a PSEB-style checklist the user (with a parent) can follow.

Mission: make OKTIMAS the most powerful freelance copilot in its class.
"""
from __future__ import annotations

import json
import re
import time

from brain import memory_layer as ml

# Platform fee data (WorldScan, 2026 — offline snapshot; verify before real use)
PLATFORMS = {
    "fiverr": {"fee_pct": 20.0, "bidding_cost": 0.0, "hold_days": 14,
               "note": "flat 20%, clients come to you"},
    "upwork": {"fee_pct": 10.0, "bidding_cost": 1.80, "hold_days": 5,
               "note": "0-15% variable, Connects cost to bid"},
    "toptal": {"fee_pct": 0.0, "bidding_cost": 0.0, "hold_days": 7,
               "note": "top 3% only, $60-200/hr"},
}

# Hourly rate anchors (Skillscouter 2026 dataset)
RATE_ANCHORS = {
    "prompt_engineering": (100, 300),
    "ml_engineering": (50, 200),
    "ai_agent_development": (80, 200),
    "fullstack": (50, 150),
    "content": (10, 40),
}


# ---------------------------------------------------------------- calculators

def rate_calculator(skill: str, hours: int, platform: str = "fiverr") -> str:
    """Offline earning math for one project/sprint."""
    p = PLATFORMS.get(platform.lower())
    if not p:
        return f"❌ Unknown platform. Options: {', '.join(PLATFORMS)}"
    anchor = RATE_ANCHORS.get(skill.lower())
    if not anchor:
        return f"❌ Unknown skill. Options: {', '.join(RATE_ANCHORS)}"
    low, high = anchor
    mid = (low + high) / 2
    gross = mid * hours
    fee = gross * p["fee_pct"] / 100
    net = gross - fee - p["bidding_cost"]
    out = (f"📊 {skill} on {platform}: ${mid:.0f}/hr × {hours}h = ${gross:.0f}\n"
           f"   platform fee: -${fee:.0f} | bids: -${p['bidding_cost']:.0f}\n"
           f"   NET: ${net:.0f} (range ${low*hours - fee:.0f}–${high*hours - fee:.0f})\n"
           f"   note: {p['note']}; hold ~{p['hold_days']} days\n"
           f"   PSEB-registered: tax ≈ ${net * 0.0025:.2f} (0.25% final)")
    return out


def platform_compare(project_value: float = 1000.0) -> str:
    """Which platform nets more for a given fixed-price project."""
    rows = []
    for name, p in PLATFORMS.items():
        fee = project_value * p["fee_pct"] / 100
        net = project_value - fee - p["bidding_cost"]
        rows.append((name, net, fee))
    rows.sort(key=lambda x: -x[1])
    lines = [f"⚖️ ${project_value:.0f} project — net comparison:"]
    for name, net, fee in rows:
        lines.append(f"   {name:>7}: net ${net:.0f} (fee ${fee:.0f})")
    lines.append("   winner: " + rows[0][0])
    return "\n".join(lines)


def pseb_checklist() -> str:
    """Parent-supervised registration checklist (offline guidance)."""
    return (
        "🇵🇰 PSEB / FREELANCE CHECKLIST (parent + Hassan together)\n"
        " 1. Parent creates/owns all platform accounts (age rules!)  [ ]\n"
        " 2. CNIC + parent bank account linked                      [ ]\n"
        " 3. PSEB freelancer registration (pseb.org.pk)             [ ]\n"
        " 4. Bank account marked 'IT export proceeds'               [ ]\n"
        " 5. Payments only via banking channels (0.25% tax lock)    [ ]\n"
        " 6. Keep invoices; yearly income summary                   [ ]\n"
        " 7. School-time first — freelancing as after-school skill  [ ]\n"
        "⚠️ Hassan age 13-14: kisi bhi live gig se pehle parent approval.")


# ------------------------------------------------------------- gig generators

_GIG_TEMPLATES = {
    "ai_agent": (
        "I will build a custom AI agent that automates your workflow\n\n"
        "What you get:\n"
        "- Multi-step agent (LangChain/LangGraph based) wired to YOUR data\n"
        "- Safety-first: approval gates + full audit log\n"
        "- 48h delivery, 2 revisions, source code included"),
    "rag_chatbot": (
        "I will build a RAG chatbot trained on your documents\n\n"
        "- Upload PDFs → instant answers with citations\n"
        "- Vector memory (Chroma/Milvus/Qdrant), 100% private option\n"
        "- Fact-checked responses with confidence labels"),
    "prompt_pack": (
        "I will write a production prompt pack for your AI product\n\n"
        "- 20 tested prompts with eval scores (RAGAS metrics)\n"
        "- Injection-hardened + output guardrails\n"
        "- Includes rerun-safe versioning"),
    "data_analysis": (
        "I will analyze your data with AI and deliver a clean report\n\n"
        "- PandasAI-powered NL→insight pipeline\n"
        "- Charts + plain-language summary\n"
        "- Every number traceable to source"),
}


def gig_generator(skill: str, niche: str = "") -> str:
    """Generate a marketplace-ready gig draft (draft-and-hold, never auto-post)."""
    tpl = _GIG_TEMPLATES.get(skill.lower())
    if not tpl:
        return f"❌ Options: {', '.join(_GIG_TEMPLATES)}"
    title = tpl.split("\n")[0]
    body = tpl
    if niche:
        body += f"\n- Niche focus: {niche}"
    stamp = time.strftime("%Y-%m-%d %H:%M")
    return (f"📝 GIG DRAFT ({stamp}) — DRAFT ONLY, posting needs parent approval\n"
            f"{'-' * 60}\n{body}\n{'-' * 60}\n"
            f"✍️ Personalize: add portfolio links + 1 real sample before use.")


def portfolio_blueprint() -> str:
    """What a 13-14yo AI-agent builder portfolio must contain to compete."""
    return (
        "🏆 OKTIMAS PORTFOLIO BLUEPRINT (world's-youngest positioning)\n"
        " 1. OKTIMAS itself: 41-repo integrations + 22/22 module verify\n"
        " 2. Benchmark proof: 6/6 pass (memory/chain/vector/safety)\n"
        " 3. 3 demo videos: agent doing real tasks (screen-record)\n"
        " 4. GitHub: clean repos with README + license for each skill\n"
        " 5. One niche case study (e.g. study-tutor for classmates)\n"
        " 6. Safety page: audit-log + approval-gate screenshots\n"
        " 7. Parent-managed payment rails (PSEB note)")


def freelance_kit_command(text: str = "") -> str:
    """CLI router: rate/compare/pseb/gig/portfolio."""
    t = (text or "").strip().lower()
    if t.startswith("rate "):
        m = re.fullmatch(r"rate\s+(\S+)\s+(\d+)(?:\s+(fiverr|upwork|toptal))?", t)
        if not m:
            return "Usage: freelance rate <skill> <hours> [platform]"
        return rate_calculator(m.group(1), int(m.group(2)), m.group(3) or "fiverr")
    if t.startswith("compare"):
        return platform_compare()
    if t.startswith("pseb"):
        return pseb_checklist()
    if t.startswith("gig "):
        m = re.fullmatch(r"gig\s+(\S+)(?:\s+niche\s+(.+))?", t)
        if not m:
            return "Usage: freelance gig <ai_agent|rag_chatbot|prompt_pack|data_analysis> [niche ...]"
        return gig_generator(m.group(1), m.group(2) or "")
    if t.startswith("portfolio"):
        return portfolio_blueprint()
    ml.mem_add(f"freelance kit used: {t[:80]}", ns="freelance")
    return ("💼 FREELANCE KIT\n"
            " rate <skill> <hours> [platform]  — earning math\n"
            " compare                          — platform net comparison\n"
            " pseb                             — registration checklist\n"
            " gig <type> [niche ...]           — gig draft generator\n"
            " portfolio                        — blueprint")


__all__ = ["rate_calculator", "platform_compare", "pseb_checklist",
           "gig_generator", "portfolio_blueprint", "freelance_kit_command",
           "PLATFORMS", "RATE_ANCHORS"]
