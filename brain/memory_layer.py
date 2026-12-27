"""mem0-style memory layer for OKTIMAS.

Feature Source: mem0ai/mem0 — pattern adopted: memory add/search/get with
namespace + salience score + dedupe. House implementation.

Commands (via handle_memory_command, `mem ...`):
    mem add <text> [ns]                    — memory save (auto salience)
    mem search <query> [ns] [k]            — top-k semantic match
    mem list [ns] / mem forget <id> [ns]
"""

from __future__ import annotations

import json
import os
import re

STATE_FILE = os.path.join(os.path.dirname(__file__), "memory_state.json")
_STOP = {"the", "a", "an", "is", "are", "was", "were", "to", "of", "in",
         "and", "or", "for", "on", "with", "at", "by", "it", "this", "that"}


def _now() -> str:
    import time
    return time.strftime("%Y-%m-%d %H:%M:%S")


def _load() -> dict:
    try:
        with open(STATE_FILE, encoding="utf-8") as f:
            s = json.load(f)
        if not isinstance(s, dict):
            raise ValueError
        s.setdefault("memories", [])
        s.setdefault("next_id", 1)
        return s
    except Exception:
        return {"memories": [], "next_id": 1}


def _save(s: dict) -> None:
    d = os.path.dirname(STATE_FILE)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(s, f, ensure_ascii=False, indent=2)


def _tokens(text: str):
    return {w for w in re.findall(r"[a-z0-9]+", str(text).casefold())
            if w not in _STOP}


def _salience(text: str) -> float:
    """Simple salience: length + numeric density + proper nouns."""
    words = _tokens(text)
    base = min(len(words) / 8.0, 1.5)
    numerics = sum(ch.isdigit() for ch in text)
    caps = sum(w.isupper() for w in re.findall(r"[A-Z][a-zA-Z]+", text))
    return round(base + min(numerics / 20.0, 0.5) + min(caps / 10.0, 0.5), 2)


def mem_add(text: str, ns: str = "default") -> str:
    text = str(text or "").strip()
    if len(text) < 3:
        return "❌ Memory text do — 'mem add Customer prefers email'"
    s = _load()
    ns = (ns or "default").strip().casefold()
    for m in s["memories"]:
        if m["ns"] == ns and _tokens(m["text"]) == _tokens(text):
            return (f"♻️ DUPLICATE — already stored as M-{m['id']} "
                    f"({m['ns']})")
    mid = int(s.get("next_id", 1))
    s["next_id"] = mid + 1
    s["memories"].append({"id": mid, "ns": ns, "text": text,
                          "salience": _salience(text), "t": _now()})
    _save(s)
    return (f"🧠 MEMORY M-{mid} [{ns}] salience {_salience(text)}\n"
            f"   {text[:120]}")


def mem_search(query: str, ns: str = "", k: int = 5) -> str:
    """Token-overlap + salience ranked; ns filter optional."""
    q = _tokens(query)
    if not q:
        return "❌ Query do — 'mem search customer preference'"
    s = _load()
    ns = (ns or "").strip().casefold()
    scored = []
    for m in s["memories"]:
        if ns and m["ns"] != ns:
            continue
        t = _tokens(m["text"])
        overlap = len(q & t) / max(len(q), 1)
        if overlap <= 0:
            continue
        scored.append((overlap * 0.7 + m["salience"] * 0.3, m))
    scored.sort(key=lambda p: p[0], reverse=True)
    if not scored:
        return f"Koi match nahi{' in ' + ns if ns else ''} — mem add pehle."
    lines = [f"🔎 {min(k, len(scored))} results:"]
    for sc, m in scored[:k]:
        lines.append(f"  M-{m['id']} [{m['ns']}] {sc:.2f}: {m['text'][:100]}")
    return "\n".join(lines)


def mem_list(ns: str = "") -> str:
    s = _load()
    ns = (ns or "").strip().casefold()
    rows = [m for m in s["memories"] if not ns or m["ns"] == ns]
    if not rows:
        return f"Koi memory nahi{' in ' + ns if ns else ''}."
    lines = [f"🧠 {len(rows)} memories:"]
    for m in sorted(rows, key=lambda x: x["id"]):
        lines.append(f"  M-{m['id']} [{m['ns']}] {m['salience']}: "
                     f"{m['text'][:80]}")
    return "\n".join(lines)


def mem_clear(ns: str = "", confirm: bool = False, backup: bool = True) -> str:
    """Clear memory safely. Requires confirm=true; writes a .bak before wiping.

    `ns` clears one namespace; empty `ns` clears all namespaces.  Does not touch
    memory-bank project docs, source code, logs, or secrets.
    """
    if not confirm:
        return "❌ mem_clear needs confirm=true; no memory changed."
    s = _load()
    if backup:
        try:
            import shutil
            backup_path = STATE_FILE + ".bak"
            if os.path.exists(STATE_FILE):
                shutil.copy2(STATE_FILE, backup_path)
        except Exception:
            pass
    ns = (ns or "").strip().casefold()
    if ns and ns not in {"all", "*"}:
        before = len(s["memories"])
        s["memories"] = [m for m in s["memories"] if m.get("ns", "").casefold() != ns]
        _save(s)
        return f"🗑 memory namespace '{ns}' cleared: {before - len(s['memories'])} removed."
    removed = len(s["memories"])
    s["memories"] = []
    s["next_id"] = 1
    _save(s)
    return f"🗑 all memory cleared: {removed} removed; backup .bak written when available."


def clear_memory(ns: str = "", confirm: bool = False, backup: bool = True) -> str:
    """Alias for mem_clear."""
    return mem_clear(ns=ns, confirm=confirm, backup=backup)


def mem_forget(target: str, ns: str = "") -> str:
    """ID ya token-match se delete."""
    s = _load()
    ns = (ns or "").strip().casefold()
    tgt = str(target or "").strip()
    if tgt.isdigit():
        before = len(s["memories"])
        s["memories"] = [m for m in s["memories"]
                         if not (str(m["id"]) == tgt
                                 and (not ns or m["ns"] == ns))]
        removed = before - len(s["memories"])
        _save(s)
        return f"🗑 M-{tgt} forgotten." if removed else f"❌ M-{tgt} nahi mila."
    hits = [m for m in s["memories"]
            if (not ns or m["ns"] == ns) and (_tokens(tgt) & _tokens(m["text"]))]
    if not hits:
        return f"❌ '{tgt[:60]}' se koi match nahi."
    s["memories"] = [m for m in s["memories"] if m not in hits]
    _save(s)
    return f"🗑 {len(hits)} memories forgotten (matched '{tgt[:50]}')."


def handle_memory_command(text: str, raw: str = ""):
    """`mem ...` dispatcher — None if not a mem command."""
    t = str(text or "").strip()
    parts = t.split(maxsplit=2)
    if not parts or parts[0] != "mem":
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = parts[2] if len(parts) > 2 else ""
    if sub == "add":
        text_arg, _, ns = rest.partition(" ")
        # ns is trailing token only if user used explicit '#ns' style
        return mem_add(text_arg + (" " + ns if ns.startswith("#") else ""))
    if sub == "search":
        q, _, rest2 = rest.partition(" ")
        ns = rest2.split()[0] if rest2.split() else ""
        return mem_search(q, ns)
    if sub == "list":
        return mem_list(rest)
    if sub == "forget":
        tid, _, ns = rest.partition(" ")
        return mem_forget(tid, ns)
    if sub == "clear":
        # `mem clear [ns] confirm=true`; safe default no-op.
        confirm = "confirm=true" in rest.lower().split()
        ns = " ".join(tok for tok in rest.split() if tok.lower() != "confirm=true").strip()
        return mem_clear(ns=ns, confirm=confirm)
    return "❌ mem commands: add | search | list | forget | clear confirm=true"


def _decay(importance, half_life=100):
    """Importance-weighted forgetting curve.
    importance: current importance score (0-100)
    half_life: time steps after which importance halves
    Returns reduced importance after one time step.
    """
    return max(0, importance - (importance / half_life))


def _merge(mem1, mem2):
    """Merge two similar memories.
    mem1, mem2: memory entries with 'importance' and 'content' fields
    Returns merged memory with combined importance and averaged content.
    """
    if not mem1 or not mem2:
        return mem1 or mem2
    combined_importance = (mem1.get("importance", 0) + mem2.get("importance", 0)) / 2
    combined_content = (mem1.get("content", "") + mem2.get("content", "")) / 2
    return {"importance": combined_importance, "content": combined_content}


def mem_recent(n=10):
    """Return recent conversation entries.
    n: number of entries to return
    Returns list of recent memory entries from the conversation history.
    """
    from brain import memory_layer as ml
    # Get recent entries from the memory store
    entries = ml.mem_list() if hasattr(ml, 'mem_list') else ""
    if not entries or entries == "Koi memory nahi":
        return []
    # Parse string entries - format: "M-<id>: <content>"
    parsed = []
    for line in entries.split("\n"):
        if line.strip().startswith("M-"):
            parsed.append(line.split(": ", 1)[1] if ": " in line else line.strip())
    return parsed[-n:] if parsed else []


def mem_stats():
    """Return memory statistics.
    Returns dictionary with total entries, average importance, decayed importance.
    """
    from brain import memory_layer as ml
    entries = ml.mem_list() if hasattr(ml, 'mem_list') else ""
    if not entries or entries == "Koi memory nahi":
        return {"total": 0, "avg_importance": 0, "decayed_importance": 0}
    # Parse string entries - format: "M-<id>: <content> [importance: X]"
    total = 0
    importance_sum = 0
    count = 0
    for line in entries.split("\n"):
        if line.strip().startswith("M-"):
            parts = line.split(": ")
            if len(parts) > 1:
                content = parts[1]
                # Try to extract importance if present
                imp_part = parts[1] if len(parts) > 1 else ""
                imp_val = 0
                if "importance:" in imp_part:
                    try:
                        imp_val = float(imp_part.split("importance:")[1].split()[0])
                    except:
                        imp_val = 0
                importance_sum += imp_val
                count += 1
                total += 1
    avg_importance = importance_sum / count if count > 0 else 0
    decayed_importance = sum(_decay(i) for i in [0]*count) / count if count > 0 else 0
    return {"total": total, "avg_importance": avg_importance, "decayed_importance": decayed_importance}


def mem_commands():
    """List available mem commands."""
    return [
        "add <text> [ns]",
        "search <query> [ns]",
        "recent [n]",
        "stats",
        "forget <tid>",
        "list",
        "merge <tid1> <tid2>"
    ]
