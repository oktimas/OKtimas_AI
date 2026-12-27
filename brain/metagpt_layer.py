"""MetaGPT pattern — SOP-driven software company for OKTIMAS.

Feature Source: FoundationAgents/MetaGPT (MIT). Signature pattern adopted:
Standard Operating Procedure chain — PM → Architect → Engineer → QA.
Har role ek assigned output produce karta hai, agli role usko review/
extend karta hai. Outputs deliverables file mein save hote hain.

Commands:
    sop create <project>            — SOP chain start (roles assign)
    sop step <project> [role]       — agli SOP step run (LLM)
    sop show <project>              — outputs + status
    sop list
"""

from __future__ import annotations

import json
import os
import re

STATE_FILE = os.path.join(os.path.dirname(__file__), "metagpt_state.json")

SOP_ROLES = [
    ("pm", "Product Manager", "requirements.md",
     "Break the goal into requirements: features, users, acceptance criteria."),
    ("architect", "Architect", "design.md",
     "Design system architecture: components, data flow, tech choices."),
    ("engineer", "Engineer", "implementation.py",
     "Write working code for the design. Include entry point + core logic."),
    ("qa", "QA Engineer", "test_plan.md",
     "Write test plan: unit cases, edge cases, acceptance criteria."),
]


def _now() -> str:
    import time
    return time.strftime("%Y-%m-%d %H:%M:%S")


def _load() -> dict:
    try:
        with open(STATE_FILE, encoding="utf-8") as f:
            s = json.load(f)
        return s if isinstance(s, dict) else {"projects": {}, "next": 1}
    except Exception:
        return {"projects": {}, "next": 1}


def _save(s: dict) -> None:
    d = os.path.dirname(STATE_FILE)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=2)


def sop_create(goal: str) -> str:
    """Naya SOP project — 4 roles auto-assigned."""
    goal = str(goal or "").strip()
    if len(goal) < 8:
        return "❌ Project goal do — 'sop create todo app with auth'"
    s = _load()
    pid = f"SOP-{int(s.get('next', 1))}"
    s["next"] = int(s.get("next", 1)) + 1
    s["projects"][pid] = {
        "goal": goal[:300], "created": _now(), "cursor": 0,
        "outputs": {},   # role -> {file, content}
    }
    _save(s)
    lines = [f"🏢 SOP PROJECT {pid}: '{goal[:70]}'",
             "   Chain: PM → Architect → Engineer → QA"]
    for role_key, role_name, fname, _ in SOP_ROLES:
        lines.append(f"   {role_name:12} → {fname}")
    lines.append("   Run: sop step " + pid)
    return "\n".join(lines)


def sop_step(pid: str, role_filter: str = "") -> str:
    """Agli SOP role ka step run — LLM se deliverable produce."""
    s = _load()
    pid = str(pid or "").strip().upper()
    if not pid.startswith("SOP"):
        pid = "SOP-" + pid.lstrip("SOP-")
    proj = s["projects"].get(pid)
    if proj is None:
        return f"❌ Project '{pid}' nahi — 'sop create <goal>'."
    cursor = proj.get("cursor", 0)
    if cursor >= len(SOP_ROLES):
        return _completion(proj)
    role_key, role_name, fname, instruction = SOP_ROLES[cursor]
    if role_filter and role_key != role_filter.strip().casefold():
        return (f"❌ Abhi {role_name} ki baari hai "
                f"(cursor {cursor}/{len(SOP_ROLES)}).")
    # previous output context (chain)
    prev = ""
    if cursor > 0:
        prev_role = SOP_ROLES[cursor - 1][2]
        prev = proj["outputs"].get(prev_role, {}).get("content", "")[:1500]
    try:
        from brain.universal_llm import universal_llm
        prompt = (f"You are the {role_name} in a software team.\n"
                  f"Project goal: {proj['goal']}\n"
                  f"Your task: {instruction}\n"
                  + (f"Previous stage output ({prev_role}):\n{prev}\n"
                     if prev else "")
                  + "Produce your deliverable concisely (<=400 words).")
        content = str(universal_llm.ask(prompt) or "").strip()
    except Exception as exc:
        content = f"(LLM unavailable: {type(exc).__name__}) — fallback: " \
                  f"{instruction} applied to goal."
    proj["outputs"][fname] = {"role": role_name, "content": content[:6000]}
    proj["cursor"] = cursor + 1
    _save(s)
    return (f"✅ {role_name} done → {fname} ({len(content)} chars)\n"
            f"   Next: sop step {pid}")


def sop_show(pid: str) -> str:
    s = _load()
    pid = str(pid or "").strip().upper()
    if not pid.startswith("SOP"):
        pid = "SOP-" + pid.lstrip("SOP-")
    proj = s["projects"].get(pid)
    if proj is None:
        return f"❌ '{pid}' nahi mila."
    done = len(proj.get("outputs", {}))
    lines = [f"🏢 {pid} '{proj['goal'][:60]}' — {done}/4 stages done:"]
    for role_key, role_name, fname, _ in SOP_ROLES:
        out = proj["outputs"].get(fname)
        status = f"✅ {len(out['content'])} chars" if out else "⏳ pending"
        lines.append(f"  {role_name:12} {fname:20} {status}")
    if proj.get("cursor", 0) >= len(SOP_ROLES):
        lines.append("\n" + _completion(proj))
    return "\n".join(lines)


def sop_list() -> str:
    s = _load()
    if not s["projects"]:
        return "Koi SOP project nahi — 'sop create <goal>'."
    lines = ["🏢 SOP Projects:"]
    for pid, p in sorted(s["projects"].items()):
        lines.append(f"  • {pid} '{p['goal'][:50]}' — "
                     f"{len(p.get('outputs', {}))}/4 done")
    return "\n".join(lines)


def _completion(proj: dict) -> str:
    files = ", ".join(proj.get("outputs", {}).keys())
    return (f"🏁 SOP COMPLETE — deliverables: {files}\n"
            "   (outputs memory mein save hain — 'sop show' se parho)")


def handle_sop_command(text: str, raw: str = ""):
    """`sop ...` dispatcher — None if not matching."""
    t = str(text or "").strip()
    parts = t.split(maxsplit=2)
    if not parts or parts[0] != "sop":
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = parts[2] if len(parts) > 2 else ""
    if sub == "create":
        return sop_create(rest)
    if sub == "step":
        pid, _, role = rest.partition(" ")
        return sop_step(pid, role)
    if sub == "show":
        return sop_show(rest)
    if sub == "list":
        return sop_list()
    return "❌ sop commands: create <goal> | step <id> [role] | show <id> | list"
