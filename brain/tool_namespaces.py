"""Namespace + alias layer over the OKTIMAS tool registry.

The registry exposes 55 `<integration>_memory_add` / `..._memory_search` pairs
(110 tools). This module adds a single namespace-aware facade and deterministic
alias resolution on top, without removing or renaming a single tool.

- family parse:   `<ns>_memory_add` / `<ns>_memory_search` -> (ns, verb)
- aliases:        `<ns>_mem_add`, `<ns>_mem_search`, `<ns>_info`
- resolve:        exact -> alias -> normalized -> fuzzy (difflib, unique best)
- facade:         memory_note_add(namespace, text), memory_note_search(...)
- discovery:      tool_search(query), tool_resolve(name), memory_namespaces()

Offline, no LLM, no network. Lazy registry import keeps import cycles out.
"""
from __future__ import annotations

import difflib
import re
from typing import Any, Dict, List, Optional, Tuple

FAMILY_RE = re.compile(r"^(?P<ns>.+?)_memory_(?P<verb>add|search)$")
_ALIAS_VERBS = {"mem_add": "memory_add", "mem_search": "memory_search", "info": "get_info"}

# Integration modules whose tool prefix differs from their Python name.
NS_ALIASES = {
    "swarm": "openai_swarm",
    "openai-swarm": "openai_swarm",
    "ms-agents": "ms_ai_agents_beginners",
    "hf-agents": "hf_agents_course",
}


def _registry():
    from brain import tool_registry as tr
    return tr


def parse_family(name: str) -> Optional[Tuple[str, str]]:
    m = FAMILY_RE.match(name or "")
    return (m.group("ns"), m.group("verb")) if m else None


def memory_families() -> Dict[str, Dict[str, str]]:
    """namespace -> {"add": tool_name, "search": tool_name} (only complete pairs kept)."""
    fam: Dict[str, Dict[str, str]] = {}
    for name in _registry().TOOLS:
        hit = parse_family(name)
        if hit:
            ns, verb = hit
            fam.setdefault(ns, {})[verb] = name
    return fam


def _alias_table() -> Dict[str, str]:
    tools = _registry().TOOLS
    table: Dict[str, str] = {}
    for name in tools:
        table[name.lower()] = name
        if name.endswith("_get_info"):
            table[name[:-len("_get_info")] + "_info"] = name
        hit = parse_family(name)
        if hit:
            ns, verb = hit
            table[f"{ns}_mem_{verb}"] = name
    for alias, target in NS_ALIASES.items():
        for verb in ("memory_add", "memory_search", "get_info"):
            src = f"{alias}_{verb}"
            dst = f"{target}_{verb}"
            if dst.lower() in table:
                table[src.lower()] = table[dst.lower()]
    table["mem_add"] = "memory_note_add"
    table["mem_search"] = "memory_note_search"
    table["tools"] = "tool_search"
    return table


def _norm(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", (name or "").strip().lower()).strip("_")


def resolve(name: str) -> Dict[str, Any]:
    """Resolve any spoken/typed variant to a registry tool name.

    method: exact | alias | normalized | fuzzy | none
    """
    tools = _registry().TOOLS
    raw = (name or "").strip()
    if raw in tools:
        return {"requested": name, "name": raw, "method": "exact", "namespace": (parse_family(raw) or (None,))[0]}
    low = raw.lower()
    table = _alias_table()
    if low in table and table[low] in tools:
        target = table[low]
        return {"requested": name, "name": target, "method": "alias", "namespace": (parse_family(target) or (None,))[0]}
    norm = _norm(raw)
    if norm in table and table[norm] in tools:
        target = table[norm]
        return {"requested": name, "name": target, "method": "normalized", "namespace": (parse_family(target) or (None,))[0]}
    pool = list(table.keys())
    close = difflib.get_close_matches(norm, pool, n=2, cutoff=0.8)
    if close:
        target = table[close[0]]
        method = "fuzzy" if len(close) == 1 or close[0] != close[1] else "fuzzy"
        return {"requested": name, "name": target, "method": method, "namespace": (parse_family(target) or (None,))[0]}
    return {"requested": name, "name": "", "method": "none", "namespace": None}


def _call_first(fn, value, k=None):
    """Call integration functions whose signatures vary: (text) | (query, k) | (query, ns, k)."""
    import inspect
    try:
        params = list(inspect.signature(fn).parameters.values())
    except (TypeError, ValueError):
        return fn(value) if k is None else fn(value, k)
    names = [p.name for p in params]
    pos = [p for p in params if p.kind in (p.POSITIONAL_ONLY, p.POSITIONAL_OR_KEYWORD)]
    if k is not None and len(pos) >= 2:
        return fn(value, k)
    return fn(value)


def memory_note_add(namespace: str = "default", text: str = "") -> Any:
    """Store a note in one namespace via the integration pair, else memory_layer."""
    text = (text or "").strip()
    if not text:
        return {"ok": False, "error": "text required"}
    ns = NS_ALIASES.get((namespace or "").lower(), _norm(namespace) or "default")
    pair = memory_families().get(ns) or {}
    if pair.get("add"):
        fn = _registry().TOOLS[pair["add"]]["func"]
        return {"ok": True, "namespace": ns, "via": pair["add"], "result": _call_first(fn, text)}
    from brain import memory_layer as ml
    return {"ok": True, "namespace": ns, "via": "memory_layer", "result": ml.mem_add(text, ns=ns)}


def memory_note_search(namespace: str = "default", query: str = "", k: int = 3) -> Any:
    """Search one namespace via the integration pair, else memory_layer."""
    query = (query or "").strip()
    if not query:
        return {"ok": False, "error": "query required"}
    ns = NS_ALIASES.get((namespace or "").lower(), _norm(namespace) or "default")
    pair = memory_families().get(ns) or {}
    if pair.get("search"):
        fn = _registry().TOOLS[pair["search"]]["func"]
        return {"ok": True, "namespace": ns, "via": pair["search"], "result": _call_first(fn, query, int(k))}
    from brain import memory_layer as ml
    return {"ok": True, "namespace": ns, "via": "memory_layer", "result": ml.mem_search(query, ns=ns, k=int(k))}


def memory_namespaces() -> Dict[str, Any]:
    fam = memory_families()
    rows = [{"namespace": ns, "add": v.get("add", ""), "search": v.get("search", "")}
            for ns, v in sorted(fam.items())]
    return {"count": len(rows), "namespaces": rows,
            "note": "Use memory_note_add / memory_note_search with any namespace."}


def namespace_index() -> Dict[str, List[str]]:
    """namespace -> tool names, from the 55 memory families plus category groups."""
    idx: Dict[str, List[str]] = {}
    for ns, verbs in memory_families().items():
        idx[f"memory:{ns}"] = sorted(verbs.values())
    for cat, keys in getattr(_registry(), "_CATEGORIES", {}).items():
        names: List[str] = []
        for pat in keys:
            if pat.endswith("*"):
                names += [n for n in _registry().TOOLS if n.startswith(pat[:-1])]
            elif pat in _registry().TOOLS:
                names.append(pat)
        idx[f"category:{cat}"] = sorted(set(names))
    return idx


def tool_resolve(name: str = "") -> Dict[str, Any]:
    res = resolve(name)
    if res["name"]:
        info = _registry().TOOLS[res["name"]]
        res["desc"] = info.get("desc", "")
        res["params"] = list(info.get("params", []))
    return res


def tool_search(query: str = "", k: int = 5) -> Dict[str, Any]:
    """Alias-aware search: registry find_tools plus facade boost for memory asks."""
    q = (query or "").strip()
    if not q:
        return {"query": q, "hits": []}
    hits = _registry().find_tools(q, k=max(int(k), 5))
    low = q.lower()
    if "memory" in low or "yaad" in low or "yad" in low:
        verb = "memory_note_search" if any(w in low for w in ("search", "dhoondo", "find", "recall", "khoj")) else "memory_note_add"
        hits.insert(0, {"name": verb, "desc": _registry().TOOLS[verb]["desc"], "score": 1.0})
    seen = set()
    out = []
    for h in hits:
        if h["name"] in seen:
            continue
        seen.add(h["name"])
        out.append(h)
    return {"query": q, "hits": out[:int(k)]}


__all__ = [
    "parse_family", "memory_families", "resolve", "memory_note_add",
    "memory_note_search", "memory_namespaces", "namespace_index",
    "tool_resolve", "tool_search",
]
