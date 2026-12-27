"""Empire tool hints for the agent loop.

`MasterBrain.think()` already injects a `[MATCHED SKILL]` playbook.  This module
does the same for the 550-repo programme: given the user's command it returns a
tiny, high-confidence `[EMPIRE TOOLS]` block naming at most two ready-to-call
tools (with their op), or an empty string when nothing is a confident match.

Design rules
    * never raises, never blocks: any failure returns "" (agent loop is sacred)
    * cheap: route_task is lexical, cached per command string
    * honest: only suggests when the routing score clears a threshold
"""
from __future__ import annotations

from collections import OrderedDict
from typing import Any, Dict, List, Optional, Tuple

_CACHE: "OrderedDict[str, str]" = OrderedDict()
_CACHE_MAX = 128
DEFAULT_K = 2
DEFAULT_MIN_SCORE = 1.0


def _normalise(text: Any) -> str:
    return " ".join(str(text or "").strip().lower().split())[:400]


def suggest(text: Any, k: int = DEFAULT_K,
            min_score: float = DEFAULT_MIN_SCORE) -> List[Dict[str, Any]]:
    """Top-k empire routes for a command (empty list when nothing is confident)."""
    cmd = _normalise(text)
    if len(cmd) < 8:
        return []
    try:
        from brain import empire_repos as er
        out = er.route_task(cmd, k=max(1, min(int(k or DEFAULT_K), 5)))
    except Exception:
        return []
    if not out.get("ok"):
        return []
    keep = [r for r in out.get("routes", []) if r.get("score", 0) >= min_score and r.get("slug")]
    return keep


def planner_hint(text: Any, k: int = DEFAULT_K,
                 min_score: float = DEFAULT_MIN_SCORE) -> str:
    """Prompt block for the agent: `[EMPIRE TOOLS]` + at most k tool lines.

    Returns "" when the command does not confidently match any repo tool, so the
    prompt stays clean for ordinary chat.
    """
    cmd = _normalise(text)
    if cmd in _CACHE:
        _CACHE.move_to_end(cmd)
        return _CACHE[cmd]
    routes = suggest(cmd, k=k, min_score=min_score)
    if not routes:
        hint = ""
    else:
        lines = ["[EMPIRE TOOLS — ye 550-repo programme ke ready tools hain. "
                 "Agar kaam inse seedha hota hai to inhein steps mein use karo; "
                 "warna ignore karo. Inputs ke liye tool ka `op` aur INFO dekho.]"]
        for route in routes:
            lines.append("  - tool `%s` op `%s` — %s (score %.2f)" % (
                "empire_" + _slug_id(route["slug"]), route["op"],
                str(route.get("summary") or route["slug"])[:90], route["score"]))
        hint = "\n".join(lines)
    _CACHE[cmd] = hint
    if len(_CACHE) > _CACHE_MAX:
        _CACHE.popitem(last=False)
    return hint


def _slug_id(slug: str) -> str:
    try:
        from brain import empire_repos as er
        return er.slug_of({"slug": slug})
    except Exception:
        import re
        return re.sub(r"[^a-z0-9]+", "_", str(slug).lower()).strip("_")[:60]


def clear_cache() -> None:
    """Testing helper."""
    _CACHE.clear()


__all__ = ["suggest", "planner_hint", "clear_cache", "DEFAULT_K", "DEFAULT_MIN_SCORE"]
