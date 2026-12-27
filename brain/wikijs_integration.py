"""Wiki.js (#191) + HedgeDoc (#203) — wiki note contracts, native OKTIMAS integration.

Upstreams:
    https://github.com/Requarks/wiki      AGPL-3.0
    https://github.com/hedgedoc/hedgedoc  AGPL-3.0
Both verified via GitHub API 2026-12-10. No upstream code is copied or linked;
this module implements the public GraphQL/markdown note contracts independently.

Ops (offline, deterministic)
    wikijs_query(limit, filter)       Wiki.js GraphQL pages.list query text
    hedgedoc_parse_note(text)         frontmatter + title + body + tags
    hedgedoc_build_note(title, ...)   note with YAML frontmatter (round-trip)
    wiki_url(base, path)              safe URL builder
    info()

Safety
    * Fully offline; network is the caller's decision.
    * Errors -> {"ok": False}; never raises into the loop.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List

REPO = "https://github.com/Requarks/wiki"
LICENSE = "AGPL-3.0"
LICENSE_VERIFIED = "GitHub API 2026-12-10 (Wiki.js AGPL-3.0, HedgeDoc AGPL-3.0); no code copied"


def _text(value: Any, limit: int = 2000) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def wikijs_query(limit: int = 25, path_filter: str = "") -> Dict[str, Any]:
    """Build a Wiki.js pages.list GraphQL query (offline)."""
    try:
        cap = max(1, min(int(limit or 25), 100))
    except Exception:
        return {"ok": False, "error": "limit must be an integer"}
    where = ""
    if path_filter:
        where = f', filter: {{ path: "{_text(path_filter, 200)}" }}'
    query = (
        "query { pages { list(limit: %d%s) { id path title description "
        "contentType createdAt updatedAt } } }" % (cap, where)
    )
    return {"ok": True, "query": query, "limit": cap,
            "endpoint": "/graphql", "operation": "pages.list"}


def hedgedoc_parse_note(payload: str) -> Dict[str, Any]:
    """Parse a HedgeDoc note: YAML frontmatter + markdown title/body (offline)."""
    if not isinstance(payload, str):
        return {"ok": False, "error": "payload must be a string"}
    if len(payload) > 1_000_000:
        return {"ok": False, "error": "payload too large (> 1 MB)"}
    text = payload.replace("\r\n", "\n").replace("\r", "\n")
    meta: Dict[str, str] = {}
    body = text
    match = re.match(r"^---\n(.*?)\n---\n?(.*)$", text, re.S)
    if match:
        for line in match.group(1).split("\n"):
            if ":" in line:
                key, _, value = line.partition(":")
                meta[_text(key, 60).strip()] = _text(value, 500).strip()
        body = match.group(2)
    title = ""
    body = body.lstrip("\n")
    body_lines = body.split("\n")
    if body_lines and re.match(r"^#\s+", body_lines[0]):
        title = _text(body_lines[0][2:], 300)
        body = "\n".join(body_lines[1:]).lstrip("\n")
    tags: List[str] = []
    raw_tags = meta.get("tags", "")
    if raw_tags:
        tags = [_text(t, 80) for t in re.split(r"[,\s]+", raw_tags.strip("[]")) if t.strip()]
    return {"ok": True, "title": title, "body": body,
            "frontmatter": meta, "tags": tags[:20],
            "chars": len(payload)}


def hedgedoc_build_note(title: str, body: str = "", tags: Any = None,
                        description: str = "") -> Dict[str, Any]:
    """Build a HedgeDoc note with YAML frontmatter (offline)."""
    name = _text(title, 300)
    if not name:
        return {"ok": False, "error": "title is required"}
    tag_list: List[str] = []
    if isinstance(tags, (list, tuple)):
        tag_list = [_text(t, 60) for t in tags if _text(t, 60)][:20]
    elif tags:
        tag_list = [_text(t, 60) for t in re.split(r"[,\s]+", _text(tags, 300)) if t][:20]
    lines = ["---"]
    if tag_list:
        lines.append("tags: [" + ", ".join(tag_list) + "]")
    if description:
        lines.append(f"description: {_text(description, 300)}")
    lines += ["---", "", f"# {name}", ""]
    note = "\n".join(lines) + "\n" + (body or "")
    return {"ok": True, "note": note, "tags": tag_list}


def wiki_url(base: str, path: str = "") -> Dict[str, Any]:
    """Build a wiki page URL safely (offline)."""
    root = _text(base, 300).rstrip("/")
    if not root.startswith(("http://", "https://")):
        return {"ok": False, "error": "base must be http(s)"}
    route = _text(path, 300).strip("/")
    return {"ok": True, "url": root + ("/" + route if route else "/")}


def info() -> Dict[str, Any]:
    return {
        "numbers": [191, 203],
        "name": "Wiki.js + HedgeDoc",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": LICENSE_VERIFIED,
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["wikijs_query", "hedgedoc_parse_note", "hedgedoc_build_note", "wiki_url", "info"],
        "native_tools": ["wikijs_query", "hedge_parse", "hedge_build", "wiki_url", "wiki_info"],
        "note": "independent GraphQL/note contracts; AGPL code not copied",
    }


def tool_wikijs_query(limit: int = 25, path_filter: str = "") -> Dict[str, Any]:
    return wikijs_query(limit, path_filter)


def tool_hedge_parse(payload: str) -> Dict[str, Any]:
    return hedgedoc_parse_note(payload)


def tool_hedge_build(title: str, body: str = "", tags: Any = None,
                     description: str = "") -> Dict[str, Any]:
    return hedgedoc_build_note(title, body, tags, description)


def tool_wiki_url(base: str, path: str = "") -> Dict[str, Any]:
    return wiki_url(base, path)


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "wikijs_query", "hedgedoc_parse_note",
           "hedgedoc_build_note", "wiki_url", "info", "tool_wikijs_query",
           "tool_hedge_parse", "tool_hedge_build", "tool_wiki_url", "tool_info"]
