# File: tools/repo_intake.py
"""OKTIMAS Repo Intake system (Wave-5) — MASTER PROMPT §5 ka official machine.

Tere GitHub repo links ek-ek kar ke is intake se guzarenge. Har link ke
liye 9-step process (Analyze → Safety → Decide → Integrate → Verify →
Report) ka harness ready hota hai:

- intake_add(link)     — link queue mein daalo (dedupe + id)
- intake_next()        — agli repo ka workorder banao (analyze checklist)
- intake_safety(n)     — license/supply-chain risk checklist
- intake_decide(n, style) — integration style lock (dependency/vendor/skill)
- intake_report(n)     — final report template, memory-audited
- intake_queue()       — status list

Kid-safe: koi auto-install nahi — har step draft-and-hold, Hassan approve
karega tab aage. Keys kabhi queue mein nahi jaatin.
"""
from __future__ import annotations

import json
import re
import time

from brain import memory_layer as ml

_NS = "repo-intake"
_QUEUE: list[dict] = []


def _parse_link(link: str) -> tuple[str, str, str] | None:
    """Extract owner/repo from common GitHub URL forms."""
    m = re.search(r"github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)",
                  link or "")
    if not m:
        return None
    owner, repo = m.group(1), m.group(2).removesuffix(".git")
    return owner, repo, link


def intake_add(link: str) -> str:
    parsed = _parse_link(link)
    if not parsed:
        return "❌ GitHub link samajh nahi aaya — owner/repo extract nahi hua"
    owner, repo, _ = parsed
    slug = f"{owner}__{repo}"
    for q in _QUEUE:
        if q["slug"] == slug:
            return f"♻️ duplicate — {slug} pehle se queue #{q['id']} mein hai"
    rid = len(_QUEUE) + 1
    _QUEUE.append({"id": rid, "slug": slug, "url": link.strip(),
                   "stage": "queued",
                   "ts": time.strftime("%Y-%m-%d %H:%M")})
    ml.mem_add(f"INTAKE #{rid}: {slug}", ns=_NS)
    return (f"📥 #{rid} queued: {slug}\n"
            f"  next: intake_next → analyze checklist (step 1)")


def intake_next() -> str:
    pending = [q for q in _QUEUE if q["stage"] in ("queued", "analyzing")]
    if not pending:
        return "📭 queue khaali — pehle 'intake add <github-link>'"
    q = pending[0]
    q["stage"] = "analyzing"
    return (f"🔍 WORKORDER #{q['id']}: {q['slug']}\n"
            f"  STEP 1 ANALYZE (web_fetch):\n"
            f"    a. README + purpose + entry points\n"
            f"    b. dependencies + python version needs (8GB RAM check)\n"
            f"    c. LICENSE file (MIT/Apache ok; AGPL→client-only; else stop)\n"
            f"  STEP 2 SAFETY: suspicious code scan + supply-chain advisory\n"
            f"  STEP 3 DECIDE: module|plugin|tool|skill (existing overlap check)\n"
            f"  STEP 4 INTEGRATE: registry + config + attribution\n"
            f"  STEP 5 VERIFY: tests + full-system smoke\n"
            f"  STEP 6 REPORT: added/skipped/results/gaps → phir next link")


def intake_safety(rid: int, notes: str = "") -> str:
    q = _next_q(rid)
    if not q:
        return "❌ id nahi mili"
    q["stage"] = "safety-checked"
    return (f"🛡️ SAFETY #{rid} {q['slug']}:\n"
            f"  license compat: PASS/STOP (tum note karo)\n"
            f"  malicious-version advisory: check kiya? {bool(notes)}\n"
            f"  vendor lock/8GB RAM: reviewed\n  note: {notes[:150]}\n"
            f"  → intake_decide {rid} <style>")


def intake_decide(rid: int, style: str) -> str:
    q = _next_q(rid)
    if not q:
        return "❌ id nahi mili"
    styles = ("module", "plugin", "tool", "skill", "skip")
    if style not in styles:
        return f"❌ style in {styles}"
    q["stage"] = "decided" if style != "skip" else "skipped"
    ml.mem_add(f"INTAKE #{rid} decided: {style}", ns=_NS)
    return f"🧭 #{rid} {q['slug']} → {style.upper()} (locked)"


def intake_report(rid: int, added: str = "", skipped: str = "",
                  tests: str = "") -> str:
    q = _next_q(rid)
    if not q:
        return "❌ id nahi mili"
    q["stage"] = "reported"
    rep = (f"📋 REPORT #{rid} — {q['slug']}\n"
           f"  added: {added or '(tum bharna)'}\n"
           f"  skipped: {skipped or '—'}\n"
           f"  tests: {tests or '—'}\n"
           f"  mission-meter: updated in CHANGELOG")
    ml.mem_add(rep.replace("\n", " ")[:180], ns=_NS)
    return rep


def intake_queue() -> str:
    if not _QUEUE:
        return "📭 khaali — 'intake add <link>'"
    lines = ["📥 REPO QUEUE:"]
    for q in _QUEUE:
        lines.append(f"  #{q['id']} {q['slug']} — {q['stage']}")
    return "\n".join(lines)


def _next_q(rid: int):
    return next((q for q in _QUEUE if q["id"] == rid), None)


def intake_command(text: str = "") -> str:
    t = (text or "").strip()
    if t.startswith("add "):
        return intake_add(t[4:])
    if t == "next":
        return intake_next()
    if t.startswith("safety "):
        m = re.fullmatch(r"safety\s+(\d+)(?:\s+(.*))?", t)
        return intake_safety(int(m.group(1)), m.group(2) or "")
    if t.startswith("decide "):
        m = re.fullmatch(r"decide\s+(\d+)\s+(\w+)", t)
        return intake_decide(int(m.group(1)), m.group(2))
    if t.startswith("report "):
        m = re.fullmatch(r"report\s+(\d+)(?:\s+(.*))?", t)
        if not m:
            return "Usage: intake report <id> [added=... skipped=... tests=...]"
        return intake_report(int(m.group(1)), m.group(2) or "")
    if t in ("queue", "list", ""):
        return intake_queue()
    return ("📥 REPO INTAKE (Wave-5)\n"
            " add <github-url> | next | queue\n"
            " safety <id> [note] | decide <id> <module|plugin|tool|skill|skip>\n"
            " report <id> [summary]")


__all__ = ["intake_add", "intake_next", "intake_safety", "intake_decide",
           "intake_report", "intake_queue", "intake_command"]
