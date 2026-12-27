"""OKTIMAS Empire Kernel — cross-agent shared brain (Wave 9).

Integrates the Wave 8 layers (crew / groupchat / flow / mem) so every
agent:
  1. RECALLS relevant memories before its run (namespace-wide, not just
     its own — cross-agent recall like a real company brain).
  2. RECORDS its output back into memory, tagged to the agent, so the
     next agent in any layer can pick it up.

Safety: kernel is OFF by default (`OKTIMAS_EMPIRE_KERNEL=on` to enable).
Existing layers keep working unchanged when off — zero regression risk.
"""

from __future__ import annotations

import os
import time


def enabled() -> bool:
    """Kernel gate — off by default, on with OKTIMAS_EMPIRE_KERNEL=on."""
    return os.environ.get("OKTIMAS_EMPIRE_KERNEL", "").strip().casefold() \
        in {"1", "true", "yes", "on"}


def recall(query: str, k: int = 3, ns: str = ""):
    """Cross-agent memory recall. Returns list of dicts (may be empty)."""
    try:
        from brain import memory_layer as ml
        text = ml.mem_search(query, ns=ns, k=k)
        rows = []
        for line in (text or "").splitlines():
            if line.strip().startswith("M-"):
                # "  M-7 [ns] 0.82: text..."
                body = line.split(": ", 1)[-1]
                rows.append({"text": body})
        return rows
    except Exception:
        return []


def remember(text: str, ns: str = "empire") -> bool:
    """Best-effort memory write. Never raises — agents must not die."""
    try:
        from brain import memory_layer as ml
        result = ml.mem_add(text, ns=ns)
        return "❌" not in result
    except Exception:
        return False


def agent_context(agent_label: str, task: str, k: int = 3) -> str:
    """Prompt prefix with recalled memories for an agent run."""
    if not enabled():
        return ""
    rows = recall(task, k=k)
    if not rows:
        return ""
    bullets = "\n".join(f"- {r['text'][:160]}" for r in rows)
    return (f"\n[EMPIRE MEMORY — relevant recalled knowledge for "
            f"'{task[:80]}':\n{bullets}\n]\n")


def record_output(agent_label: str, task: str, output: str) -> None:
    """Persist an agent's output so other agents can recall it later."""
    if not enabled() or not (output or "").strip():
        return
    ns = f"agent-{str(agent_label).strip().casefold()}" or "empire"
    summary = f"{agent_label} on '{task[:80]}': {output[:300]}"
    remember(summary, ns=ns)


def session_note(session: str, note: str) -> str:
    """Human-facing session memory save (any layer, any time)."""
    if not remember(note, ns=f"session-{session}"):
        return "❌ Memory save fail (kernel off ya store issue)."
    return f"🧠 Session '{session}' note saved."


def empire_status() -> str:
    """Kernel health — professional ops view."""
    on = enabled()
    try:
        from brain import memory_layer as ml
        count = len(ml._load()["memories"])
    except Exception:
        count = -1
    state = "🟢 ON" if on else "⚪ OFF (OKTIMAS_EMPIRE_KERNEL=on)"
    return (f"🧠 EMPIRE KERNEL: {state}\n"
            f"   Memories: {count}\n"
            f"   Recall: cross-agent (crew/gc/flow sab shared brain)\n"
            f"   Writes: best-effort, agents kabhi crash nahi hote")
