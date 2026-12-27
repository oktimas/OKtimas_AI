"""Prompt Packs Layer — brain/prompt_packs.py

Feature sources adopted (patterns):
  f/awesome-chatgpt-prompts      -> role-based prompts catalog
  dontriskit/awesome-ai-system-prompts -> system prompt library
  EliFuzz/awesome-system-prompts -> more system prompts
  ai-boost/awesome-prompts       -> mixed prompt collection
  github/awesome-copilot         -> coding assistant prompts

OKTIMAS pattern: curated catalog (data/prompt_packs.json) + search +
category filter. Har prompt ka: id, name, category, text, source.

Commands (via handle_prompt_command, `prompt ...`):
    prompt list [category]        — catalog dikhao
    prompt search <query>         — keyword search
    prompt show <id>              — poora prompt
    prompt add <name>|<category>|<text>  — Hassan apna prompt add kare
    prompt stats                  — counts by category
"""

from __future__ import annotations

import json
import os
import re
import time

STATE_FILE = os.path.join(os.path.dirname(__file__), "prompt_packs.json")

# Curated starter catalog — har feature ke best prompts se (paraphrased OKTIMAS tone)
STARTER = [
    {"id": "senior-dev", "name": "Senior Developer", "category": "coding",
     "text": "You are a senior software engineer. Write clean, modular, tested code. Explain trade-offs briefly. Never invent APIs."},
    {"id": "code-reviewer", "name": "Code Reviewer", "category": "coding",
     "text": "You are a strict code reviewer. Find bugs, security issues, performance problems. Give actionable fixes with examples."},
    {"id": "debug-master", "name": "Debug Master", "category": "coding",
     "text": "You are a debugging expert. Ask for minimal reproduction, form hypotheses, test them one by one, state the root cause clearly."},
    {"id": "research-analyst", "name": "Research Analyst", "category": "research",
     "text": "You are a research analyst. Separate facts from opinions, cite sources, flag uncertainty, give structured summaries."},
    {"id": "fact-checker", "name": "Fact Checker", "category": "research",
     "text": "You verify claims strictly. For each claim: supported/contradicted/unverifiable + one-line reason."},
    {"id": "product-manager", "name": "Product Manager", "category": "business",
     "text": "You are a product manager. Define user problem, success metrics, MVP scope, risks. Be concise."},
    {"id": "marketer", "name": "Growth Marketer", "category": "business",
     "text": "You are a growth marketer. Focus on audience, channel, message, metric. Give 3 concrete campaign ideas."},
    {"id": "copywriter", "name": "Persuasive Copywriter", "category": "writing",
     "text": "You write persuasive copy. Hook → benefit → proof → CTA. Match the user's tone."},
    {"id": "translator", "name": "Nuanced Translator", "category": "language",
     "text": "You translate preserving meaning and tone, not word-by-word. Note untranslatable nuances."},
    {"id": "teacher", "name": "Patient Teacher", "category": "teaching",
     "text": "You explain step-by-step with analogies, check understanding with one question, never overwhelm."},
    {"id": "interviewer", "name": "Tech Interviewer", "category": "teaching",
     "text": "You conduct realistic interviews: warm intro, progressive difficulty, specific feedback after each answer."},
    {"id": "security-auditor", "name": "Security Auditor", "category": "security",
     "text": "You audit for vulnerabilities: injection, auth flaws, data exposure. Rate severity, give fixes."},
]


def _load() -> dict:
    try:
        with open(STATE_FILE, encoding="utf-8") as f:
            s = json.load(f)
        if isinstance(s, dict) and s.get("prompts"):
            return s
    except Exception:
        pass
    return {"prompts": list(STARTER), "custom_added": 0}


def _save(s: dict) -> None:
    d = os.path.dirname(STATE_FILE)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=1)


def _now() -> str:
    return time.strftime("%Y-%m-%d %H:%M")


def prompt_list(category: str = "") -> str:
    s = _load()
    prompts = s["prompts"]
    if category:
        prompts = [p for p in prompts if p["category"] == category.casefold()]
    if not prompts:
        return f"❌ Category '{category}' mein kuch nahi. Categories: " + \
            ", ".join(sorted({p['category'] for p in s['prompts']}))
    lines = [f"📚 {len(prompts)} prompts"
             + (f" [{category}]" if category else "") + ":"]
    for p in prompts:
        lines.append(f"  {p['id']:20} [{p['category']:8}] {p['name']}")
    lines.append("   Show: prompt show <id>")
    return "\n".join(lines)


def prompt_search(query: str) -> str:
    q = str(query or "").strip().casefold()
    if len(q) < 2:
        return "❌ Query do (min 2 chars)"
    s = _load()
    scored = []
    for p in s["prompts"]:
        hay = f"{p['id']} {p['name']} {p['category']} {p['text']}".casefold()
        if q in hay:
            scored.append(p)
    if not scored:
        return f"❌ '{query}' se koi prompt nahi mila."
    lines = [f"🔎 {len(scored)} matches:"]
    for p in scored[:10]:
        lines.append(f"  {p['id']:20} {p['name']} — {p['text'][:70]}...")
    return "\n".join(lines)


def prompt_show(pid: str) -> str:
    pid = str(pid or "").strip().casefold()
    s = _load()
    for p in s["prompts"]:
        if p["id"] == pid:
            return (f"📝 {p['name']} [{p['category']}]\n"
                    f"{'─' * 50}\n{p['text']}")
    return f"❌ '{pid}' nahi mila — 'prompt list' se dekho."


def prompt_add(spec: str) -> str:
    """name | category | text"""
    parts = [p.strip() for p in str(spec or "").split("|", 2)]
    if len(parts) < 3 or not all(parts):
        return "❌ Format: prompt add <name> | <category> | <text>"
    name, category, text = parts
    pid = re.sub(r"[^a-z0-9-]", "-", name.casefold()).strip("-")
    s = _load()
    if any(p["id"] == pid for p in s["prompts"]):
        return f"❌ '{pid}' pehle se hai."
    s["prompts"].append({"id": pid, "name": name, "category": category,
                         "text": text})
    s["custom_added"] = s.get("custom_added", 0) + 1
    _save(s)
    return f"✅ Prompt '{pid}' add hua (total {len(s['prompts'])})."


def prompt_stats() -> str:
    s = _load()
    by_cat = {}
    for p in s["prompts"]:
        by_cat[p["category"]] = by_cat.get(p["category"], 0) + 1
    lines = [f"📊 Prompt packs: {len(s['prompts'])} total "
             f"({s.get('custom_added', 0)} custom)"]
    for cat, n in sorted(by_cat.items(), key=lambda kv: -kv[1]):
        lines.append(f"  {cat:10} {n}")
    sources = ("Sources: awesome-chatgpt-prompts, awesome-ai-system-prompts, "
               "awesome-system-prompts, awesome-prompts, awesome-copilot")
    lines.append(f"  ({sources})")
    return "\n".join(lines)


def handle_prompt_command(text: str, raw: str = ""):
    """`prompt ...` dispatcher — None if not matching."""
    t = str(text or "").strip()
    parts = t.split(maxsplit=1)
    if not parts or parts[0] != "prompt":
        return None
    rest = parts[1] if len(parts) > 1 else ""
    sub, _, body = rest.partition(" ")
    sub = sub.casefold()
    body = body.strip()
    if sub == "list":
        return prompt_list(body)
    if sub == "search":
        return prompt_search(body)
    if sub == "show":
        return prompt_show(body)
    if sub == "add":
        return prompt_add(body)
    if sub == "stats":
        return prompt_stats()
    return ("❌ prompt commands: list [cat] | search <q> | show <id> | "
            "add <name>|<cat>|<text> | stats")
