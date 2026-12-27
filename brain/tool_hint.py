"""Native tool hints — surface a specific OKTIMAS tool for a natural request.

Skills (`brain.skill_hub`) match *playbooks*; this module matches a small set of
high-value **tools** whose names users never say. It exists because
"make an explainer video about solar panels" should reach `openmontage` even
though the skill hub's strict confidence gate declines it.

Design: a handful of curated cards (tool, op, keywords, example), deterministic
keyword scoring, cached, never raises, and empty for ordinary chat.
"""
from __future__ import annotations

import re
from collections import OrderedDict
from typing import Any, Dict, List

# tool -> (op to suggest, keywords, one-line example)
TOOL_CARDS: Dict[str, Dict[str, Any]] = {
    "openmontage": {
        "op": "plan",
        "keywords": "video production make a video explainer promo montage storyboard scene plan "
                    "shot list voice over narration script render remotion captions b-roll "
                    "timeline edit aspect ratio",
        "example": "openmontage(op='plan', brief='90s explainer on solar panels', duration_s=90, aspect='9:16')",
        "note": "plans + validates the 7-stage video pipeline; rendering/publishing need approval",
    },
    "doc_extract": {
        "op": "html_to_md",
        "keywords": "extract text from html pdf document convert markdown table from file "
                    "read pdf pages scrape document structure",
        "example": "doc_extract(op='html_to_md', source='<h1>hi</h1>')",
        "note": "offline document text/structure extraction",
    },
    "web_extract_contacts": {
        "op": "check",
        "keywords": "find email phone number contact social profile on website scrape contacts",
        "example": "web_extract_contacts(url='https://example.com')",
        "note": "emails/phones/social handles from a page the user owns or may read",
    },
    "empire_route": {
        "op": "info",
        "keywords": "which repo integration tool should i use route to the right library",
        "example": "empire_route(task='quantize a 7b model to 4 bit')",
        "note": "routes a task to one of the 550 repo integrations",
    },
}

_CACHE: "OrderedDict[str, str]" = OrderedDict()
_CACHE_MAX = 128
MIN_HITS = 2
STOP = {"the", "a", "an", "for", "of", "to", "and", "or", "on", "with", "about",
        "my", "me", "please", "make", "create", "want", "need", "help", "can",
        "you", "i", "is", "it", "this", "that"}


def _tokens(text: str) -> set:
    words = {w for w in re.findall(r"[a-z0-9]+", str(text or "").lower()) if len(w) > 2}
    return {w for w in words if w not in STOP}


def score_tool(tool: str, text: Any) -> Dict[str, Any]:
    """Keyword overlap for one tool card (hits, coverage, score)."""
    card = TOOL_CARDS.get(tool) or {}
    want = _tokens(card.get("keywords", ""))
    got = _tokens(text)
    if not want or not got:
        return {"tool": tool, "hits": 0, "coverage": 0.0, "score": 0.0}
    hit = got & want
    return {"tool": tool, "hits": len(hit), "coverage": round(len(hit) / max(1, len(got)), 3),
            "score": round(len(hit) * 1.0 + len(hit) / max(1, len(got)), 3),
            "matched": sorted(hit)[:8]}


def suggest(text: Any, limit: int = 2) -> List[Dict[str, Any]]:
    """Tools worth suggesting for this request (empty when nothing is close)."""
    cmd = str(text or "").strip()
    if len(cmd) < 6:
        return []
    rows = [score_tool(t, cmd) for t in TOOL_CARDS]
    rows = [r for r in rows if r["hits"] >= MIN_HITS]
    rows.sort(key=lambda r: -r["score"])
    return rows[: max(1, min(int(limit or 2), 4))]


def tool_hint(text: Any, limit: int = 2) -> str:
    """Prompt block like `[NATIVE TOOL]` with a ready-to-call example, or ''."""
    cmd = str(text or "").strip()
    if not cmd:
        return ""
    key = cmd.lower()[:300]
    if key in _CACHE:
        _CACHE.move_to_end(key)
        return _CACHE[key]
    rows = suggest(cmd, limit)
    if not rows:
        hint = ""
    else:
        lines = ["[NATIVE TOOL — ye request is tool se seedha ho sakti hai; "
                 "Trust Core se neeche]"]
        for row in rows[:limit]:
            card = TOOL_CARDS[row["tool"]]
            lines.append("  - tool `%s` op `%s` — %s" % (row["tool"], card["op"], card["note"]))
            lines.append("    example: %s" % card["example"])
        hint = "\n".join(lines)
    _CACHE[key] = hint
    if len(_CACHE) > _CACHE_MAX:
        _CACHE.popitem(last=False)
    return hint


def clear_cache() -> None:
    """Testing helper."""
    _CACHE.clear()


__all__ = ["TOOL_CARDS", "score_tool", "suggest", "tool_hint", "clear_cache"]
