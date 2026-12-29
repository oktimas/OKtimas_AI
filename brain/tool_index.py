"""OKTIMAS tool discovery — make a 23k-tool registry actually usable.

The problem (measured 2026-12-16): ``brain/tool_registry.py`` exposes 23,165
tools and ``get_tools_description()`` returns ~2.9 MB (~770k tokens). No model
can read that in a turn, so the registry's own size hides its capability.

This module keeps the registry untouched and adds a cheap discovery surface:

    search_tools("email send")     -> top matches with name + one-line desc
    describe_tool("email_send")    -> the exact params for one tool
    tool_find(action=..., ...)     -> agent-facing wrapper (registered in TOOLS)

Everything is local, read-only, no network, no LLM call.
"""

from __future__ import annotations

import re
from typing import Any

__all__ = ["search_tools", "describe_tool", "tool_find", "registry_stats"]

_STOPWORDS = frozenset({
    "a", "an", "the", "to", "of", "in", "on", "for", "and", "or", "is", "are",
    "be", "with", "by", "at", "from", "as", "it", "this", "that", "how", "do",
    "i", "we", "you", "me", "can", "use", "tool", "tools",
})


def _registry() -> dict[str, dict[str, Any]]:
    # imported lazily: importing the registry is the expensive part and callers
    # only pay it when they actually search.
    from brain import tool_registry
    return tool_registry.TOOLS


def _tokens(query: str) -> list[str]:
    raw = [t for t in re.split(r"[^0-9a-zA-Z_]+", (query or "").lower()) if len(t) > 1]
    kept = [t for t in raw if t not in _STOPWORDS]
    return kept or raw


def registry_stats() -> dict[str, Any]:
    tools = _registry()
    total_chars = sum(len(i.get("desc", "")) for i in tools.values())
    return {
        "tools": len(tools),
        "description_chars_if_dumped": total_chars,
        "avg_desc_chars": total_chars // max(1, len(tools)),
        "namespaced": sum(1 for name in tools if "_" in name),
    }


def search_tools(query: str = "", limit: int = 20, names_only: bool = False,
                 relaxed: bool = False) -> dict[str, Any]:
    """Token-AND search over tool names and descriptions. Never raises.

    ``relaxed=True`` (used by prompt_tools for free-text commands) scores by how
    many tokens matched instead of requiring every token — "send an email to Ali"
    still finds email tools even though "ali" matches nothing.
    """
    words = _tokens(query)
    if not words:
        return {"ok": False, "error": "query required", "results": []}
    cap = max(1, min(int(limit), 100))
    hits: list[dict[str, Any]] = []
    for name, spec in _registry().items():
        desc = str(spec.get("desc", ""))
        desc_show = desc[:200]
        name_l = name.lower()
        desc_l = desc_show.lower()
        score = 0
        matched = 0
        for word in words:
            in_name = word in name_l
            in_desc = word in desc_l
            if not in_name and not in_desc:
                if not relaxed:
                    score = 0
                    matched = 0
                    break
                continue
            matched += 1
            score += 5 if in_name else 0
            score += 2 if in_desc else 0
        if not matched or not score:
            continue
        if names_only and not all(word in name_l for word in words):
            continue
        hits.append({
            "name": name,
            "score": score,
            "matched": matched,
            "desc": desc[:200],
            "params": list(spec.get("params") or [])[:12],
        })
    if relaxed:
        hits.sort(key=lambda h: (-h["matched"], -h["score"], len(h["name"]), h["name"]))
    else:
        hits.sort(key=lambda h: (-h["score"], len(h["name"]), h["name"]))
    return {
        "ok": True,
        "query": query,
        "scanned": len(_registry()),
        "matches": len(hits),
        "results": hits[:cap],
    }


def describe_tool(name: str = "") -> dict[str, Any]:
    """Full spec (desc + params) for exactly one tool."""
    key = (name or "").strip()
    if not key:
        return {"ok": False, "error": "name required"}
    tools = _registry()
    if key in tools:
        spec = tools[key]
        return {
            "ok": True,
            "name": key,
            "desc": spec.get("desc", ""),
            "params": list(spec.get("params") or []),
            "callable": callable(spec.get("func")),
        }
    # case-insensitive fallback
    for existing, spec in tools.items():
        if existing.lower() == key.lower():
            return {
                "ok": True,
                "name": existing,
                "desc": spec.get("desc", ""),
                "params": list(spec.get("params") or []),
                "callable": callable(spec.get("func")),
            }
    close = search_tools(key, limit=5).get("results", [])
    return {"ok": False, "error": f"unknown tool {name!r}",
            "suggestions": [c["name"] for c in close]}


def prompt_tools(query: str = "", limit: int = 40, max_chars: int = 20_000) -> str:
    """Prompt-sized tool directory — for planners instead of the 4.5 MB dump.

    Measured 2026-12-19: `master_brain.think()` embedded `get_tools_description()`
    (27k tools, 4.5 MB ≈ 1.1M tokens) in *every* planner prompt — no provider can
    read that. This returns a compact directory:

      1. tools that match the current command (token search)
      2. always-visible gateways (tool_find, repo911, ask_user_question)
      3. namespace directory: prefix → tool count (use tool_find to drill in)

    Deterministic, read-only, no network/LLM. Never raises (returns a minimal
    text on unexpected failure).
    """
    try:
        from collections import Counter as _Counter
        tools = _registry()
        total = len(tools)
        lines = [
            f"[TOOL DIRECTORY — {total:,} tools registered. Ye compact directory hai: "
            f"kisi bhi tool ka exact naam/params tool_find se lo.]",
        ]
        seen: set[str] = set()

        def _render(name: str) -> str:
            spec = tools.get(name, {})
            params = ", ".join(str(p) for p in (spec.get("params") or [])) or "none"
            desc = str(spec.get("desc", ""))[:120]
            return f"- {name}({params}): {desc}"

        if query:
            found = search_tools(query, limit=limit, relaxed=True)
            if found.get("results"):
                lines.append("")
                lines.append(f"RELEVANT TO THIS COMMAND (query: {query[:60]!r}):")
                for hit in found["results"]:
                    if hit["name"] in seen:
                        continue
                    seen.add(hit["name"])
                    lines.append(_render(hit["name"]))

        always = ("tool_find", "repo911", "ask_user_question")
        extra = [n for n in always if n in tools and n not in seen]
        if extra:
            lines.append("")
            lines.append("GATEWAYS:")
            for name in extra:
                seen.add(name)
                lines.append(_render(name))

        # namespace directory: big prefixes collapsed to one line each
        prefixes = _Counter(n.split("_", 1)[0] if "_" in n else n for n in tools)
        big = sorted(((p, c) for p, c in prefixes.items()
                      if c >= 10), key=lambda kv: -kv[1])
        if big:
            lines.append("")
            lines.append("NAMESPACES (use tool_find(query=\"<prefix>\") to list tools):")
            for prefix, count in big[:80]:
                lines.append(f"- {prefix}_* : {count} tools")

        lines.append("")
        lines.append(
            "OTHER TOOLS: tool_find(query=\"...\") se dhoondo (top matches + params), "
            "ya tool_find(action=\"describe\", name=\"<tool>\") se ek tool ke params lo. "
            "Tool call karte waqt exact naam use karo.")
        text = "\n".join(lines)
        if len(text) > max_chars:
            text = text[:max_chars].rsplit("\n", 1)[0] + "\n[directory truncated]"
        return text
    except Exception as exc:  # noqa: BLE001 - planner prompt must never crash
        return (f"[TOOL DIRECTORY unavailable: {exc}] Use tool_find(query=...) to "
                f"discover tool names.")


def tool_find(action: str = "search", query: str = "", name: str = "",
              limit: int = 20) -> dict[str, Any]:
    """Agent-facing discovery entry point (registered as ``tool_find``)."""
    try:
        act = (action or "search").strip().lower()
        if act in ("search", "find", "list"):
            return search_tools(query, limit=limit)
        if act in ("describe", "info", "help"):
            return describe_tool(name or query)
        if act in ("stats", "count"):
            return {"ok": True, **registry_stats()}
        return {"ok": False,
                "error": f"unknown action {action!r}",
                "actions": ["search", "describe", "stats"]}
    except Exception as exc:  # noqa: BLE001 - discovery must never crash the agent
        return {"ok": False, "error": str(exc)}
