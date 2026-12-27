"""Memary Layer v1.0 — brain/memary_layer.py

Feature adopted: kingjulio8238/Memary (**MIT**, LICENSE verbatim + ORIGIN.md in
`external/memary/`). Memary emulates human memory for agents:

  * Memory Stream      — every entity ever seen + timestamp (knowledge BREADTH)
  * Entity Knowledge Store — frequency + recency per entity (knowledge DEPTH)
  * Knowledge Graph    — entities + relations, recursive retrieval (depth<=2)
                         and multi-hop subgraph joining
  * KG writeback       — agent responses injected back into the graph
  * New context window — response + top entities + summarized chat history
  * Personas           — system persona + user persona

Native house port (stdlib-only, offline, no Ollama/OpenAI/Neo4j/FalkorDB):
deterministic entity/relation extraction (Cognee helper reuse), JSON state,
shared retrieval math, redacted audit.

Commands (`memary ...`): check | stats | stream [n] | entities [n] |
kg [n] | add <text> | query <text> | context <text> | summarize [n] |
persona system|user <text> | rewind [n] | audit [n]
"""
from __future__ import annotations

import json
import os
import re
import time
from collections import Counter
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple

VERSION = "1.0.0-oktimas-port"
SOURCE = "https://github.com/kingjulio8238/Memary"
LICENSE = "MIT"

_DATA_DIR = Path(__file__).resolve().parent / "data"
_STATE_DEFAULT = _DATA_DIR / "memary_state.json"
_AUDIT_DEFAULT = _DATA_DIR / "memary_audit.jsonl"

MAX_TEXT = 100_000
MAX_STREAM = 20_000
MAX_CHAT = 500

_USAGE = ("memary: check | stats | stream [n] | entities [n] | kg [n] | "
          "add <text> | query <text> | context <text> | summarize [n] | "
          "persona system|user <text> | rewind [n] | audit [n]")

DEFAULT_SYSTEM_PERSONA = "You are a helpful, precise assistant with long-term memory."
DEFAULT_USER_PERSONA = "The user prefers clear, concise answers."


def state_path() -> Path:
    p = os.environ.get("OKTIMAS_MEMARY_STATE")
    return Path(p) if p else _STATE_DEFAULT


def audit_path() -> Path:
    p = os.environ.get("OKTIMAS_MEMARY_AUDIT")
    return Path(p) if p else _AUDIT_DEFAULT


def _blank() -> Dict[str, Any]:
    return {
        "version": VERSION, "stream": [], "entities": {},
        "graph": {"nodes": {}, "edges": []}, "chats": [],
        "personas": {"system": DEFAULT_SYSTEM_PERSONA,
                     "user": DEFAULT_USER_PERSONA},
    }


def _load() -> Dict[str, Any]:
    try:
        s = json.loads(state_path().read_text(encoding="utf-8"))
        if not isinstance(s, dict):
            raise ValueError("state is not an object")
    except Exception:
        s = _blank()
    for k, v in _blank().items():
        s.setdefault(k, v)
    s["graph"].setdefault("nodes", {})
    s["graph"].setdefault("edges", [])
    s["personas"].setdefault("system", DEFAULT_SYSTEM_PERSONA)
    s["personas"].setdefault("user", DEFAULT_USER_PERSONA)
    return s


def _save(s: Dict[str, Any]) -> None:
    p = state_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, p)


def _audit(op: str, args: Dict[str, Any], detail: str = "") -> None:
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(), "hassan").record(
            tool="memary", arguments=args, decision="ok", status="ok",
            risk="low", detail=detail)
    except Exception:
        pass


def _extract(text: str) -> Tuple[List[str], List[Tuple[str, str, str]]]:
    """Reuse Cognee's deterministic entity/relation extractor."""
    from brain.cognee_memory import _extract_entities
    ents, rels = _extract_entities(text)
    return [e[0] for e in ents], rels


def _category(entity: str) -> str:
    e = entity.casefold()
    if any(w in e for w in ("api", "code", "python", "model", "neural",
                            "software", "database", "server")):
        return "technical"
    if any(w in e for w in ("hassan", "ali", "user", "person")):
        return "personal"
    return "general"


# ─────────────────────────────────────────────────────────────────────────────
# Memory Stream (breadth) + Entity Knowledge Store (depth)
# ─────────────────────────────────────────────────────────────────────────────
def add_memory(entities: Iterable[str], source: str = "chat") -> Dict[str, Any]:
    """Append entities to the stream + update frequency/recency store."""
    s = _load()
    names = [str(e).strip() for e in entities if str(e).strip()]
    if not names:
        return {"ok": False, "error": "no entities"}
    added = 0
    now = time.time()
    for name in names[:200]:
        if len(s["stream"]) >= MAX_STREAM:
            s["stream"] = s["stream"][-MAX_STREAM // 2:]
        s["stream"].append({"entity": name, "ts": now, "source": source})
        st = s["entities"].setdefault(name, {"count": 0, "first": now,
                                             "last": now, "category": _category(name)})
        st["count"] += 1
        st["last"] = now
        added += 1
    _save(s)
    _audit("add_memory", {"added": added, "source": source})
    return {"ok": True, "added": added, "stream_size": len(s["stream"])}


def get_memory(limit: int = 50) -> List[Dict[str, Any]]:
    return _load()["stream"][-max(1, min(int(limit), 500)):]


def entity_store(limit: int = 50) -> List[Dict[str, Any]]:
    """Entity Knowledge Store — rank by frequency AND recency."""
    s = _load()
    now = time.time()
    rows = []
    for name, st in s["entities"].items():
        age = max(0.0, now - float(st.get("last", 0)))
        recency = 1.0 / (1.0 + age / 86400.0)  # 1 day half-ish decay
        relevance = float(st.get("count", 0)) * 0.6 + recency * 0.4
        rows.append({"entity": name, "count": st.get("count", 0),
                     "last": st.get("last", 0), "recency": round(recency, 4),
                     "relevance": round(relevance, 4),
                     "category": st.get("category", "general")})
    rows.sort(key=lambda r: -r["relevance"])
    return rows[:max(1, min(int(limit), 200))]


def themes(limit: int = 10) -> Dict[str, int]:
    s = _load()
    return dict(Counter(st.get("category", "general")
                        for st in s["entities"].values()).most_common(limit))


def timeline(limit: int = 20) -> List[str]:
    s = _load()
    lines = []
    for item in s["stream"][-max(1, min(int(limit), 200)):]:
        lines.append(f"{time.strftime('%Y-%m-%d %H:%M', time.localtime(item['ts']))} "
                     f"{item['entity']}")
    return lines


def rewind(limit: int = 10) -> List[Dict[str, Any]]:
    return _load()["chats"][-max(1, min(int(limit), 100)):]


# ─────────────────────────────────────────────────────────────────────────────
# Knowledge Graph + recursive / multi-hop retrieval
# ─────────────────────────────────────────────────────────────────────────────
def kg_add(text: str) -> Dict[str, Any]:
    """Extract + insert nodes/edges into the graph (writeback path)."""
    ents, rels = _extract(text)
    s = _load()
    for name in ents[:50]:
        s["graph"]["nodes"].setdefault(name, {"type": _category(name),
                                               "created": time.time()})
    for src, dst, rel in rels[:100]:  # Cognee helper returns (src, dst, label)
        key = (src, rel, dst)
        if not any((e.get("src"), e.get("rel"), e.get("dst")) == key
                   for e in s["graph"]["edges"]):
            s["graph"]["edges"].append(
                {"src": src, "rel": rel, "dst": dst, "ts": time.time()})
    if len(s["graph"]["edges"]) > 5000:
        s["graph"]["edges"] = s["graph"]["edges"][-5000:]
    _save(s)
    return {"ok": True, "nodes": len(ents), "edges": len(rels)}


def _subgraph(seeds: List[str], depth: int = 2) -> Dict[str, Any]:
    s = _load()
    edges = s["graph"]["edges"]
    nodes = set(seeds)
    frontier = set(seeds)
    for _ in range(max(0, min(int(depth), 3))):
        nxt = set()
        for e in edges:
            if e.get("src") in frontier:
                nxt.add(e.get("dst"))
            if e.get("dst") in frontier:
                nxt.add(e.get("src"))
        nodes |= nxt
        frontier = nxt - nodes  # keep bounded
    chosen = [e for e in edges if e.get("src") in nodes or e.get("dst") in nodes]
    return {"nodes": sorted(nodes), "edges": chosen[:100]}


def recursive_retrieval(query: str, depth: int = 2) -> Dict[str, Any]:
    """Key entities -> subgraph at max depth 2 -> evidence context."""
    ents, _ = _extract(query)
    # Expand seeds: capitalized extraction may fuse "Marie Curie Warsaw" into
    # one phrase — match graph nodes by shared tokens too (Memary key entities).
    from brain.cognee_memory import _tokens as _tok
    qtok = set(_tok(query))
    seeds = list(ents)
    for node in _load()["graph"]["nodes"]:
        if qtok & set(_tok(node)) and node not in seeds:
            seeds.append(node)
    sg = _subgraph(seeds, depth)
    lines = [f"  {e['src']} --[{e['rel']}]--> {e['dst']}" for e in sg["edges"][:20]]
    return {"query": query, "entities": ents, **sg,
            "context": "\n".join(lines) if lines else "Koi KG match nahi."}


def multi_hop(queries: List[str], depth: int = 2) -> Dict[str, Any]:
    """Join multiple subgraphs into one larger subgraph (Memary multi-hop)."""
    merged_nodes, merged_edges, seen = [], [], set()
    for q in queries:
        r = recursive_retrieval(q, depth)
        for n in r["nodes"]:
            if n not in seen:
                seen.add(n)
                merged_nodes.append(n)
        for e in r["edges"]:
            key = (e.get("src"), e.get("rel"), e.get("dst"))
            if key not in seen:
                seen.add(key)
                merged_edges.append(e)
    return {"queries": list(queries), "nodes": merged_nodes,
            "edges": merged_edges[:200]}


def kg_stats(limit: int = 50) -> Dict[str, Any]:
    s = _load()
    return {"nodes": list(s["graph"]["nodes"].keys())[:limit],
            "edges": s["graph"]["edges"][:limit],
            "node_count": len(s["graph"]["nodes"]),
            "edge_count": len(s["graph"]["edges"])}


# ─────────────────────────────────────────────────────────────────────────────
# context window / agent query / personas
# ─────────────────────────────────────────────────────────────────────────────
def summarize(n: int = 10) -> str:
    rows = rewind(n)
    if not rows:
        return ""
    texts = [str(r.get("text", ""))[:120] for r in rows]
    return "Summarized past conversation: " + "; ".join(texts[:8])


def context(query: str, top: int = 5) -> str:
    ents = entity_store(top)
    kg = recursive_retrieval(query, 2)
    lines = ["MEMARY CONTEXT WINDOW:"]
    lines.append("  [persona-system] " + _load()["personas"]["system"][:160])
    lines.append("  [persona-user] " + _load()["personas"]["user"][:160])
    lines.append("  [top entities] " + ", ".join(
        f"{e['entity']}({e['count']})" for e in ents[:top]))
    lines.append("  [knowledge graph] " + kg["context"][:400])
    summary = summarize()
    if summary:
        lines.append("  " + summary[:300])
    return "\n".join(lines)


def query(text: str, writeback: bool = True) -> Dict[str, Any]:
    """Agent turn: extract -> stream -> KG retrieve -> answer -> write back."""
    t = str(text or "").strip()
    if len(t) < 3:
        return {"ok": False, "error": "text too short"}
    if len(t) > MAX_TEXT:
        return {"ok": False, "error": "text too large"}
    ents, rels = _extract(t)
    add_memory(ents, "query")
    retrieval = recursive_retrieval(t, 2)
    top = entity_store(5)
    top_names = [e["entity"] for e in top[:5]]
    answer = (f"Samajh gaya: {t[:160]}. "
              f"KG se {len(retrieval['edges'])} rishte mile. "
              f"Top entities: {', '.join(top_names) if top_names else 'none'}.")
    s = _load()
    if len(s["chats"]) >= MAX_CHAT:
        s["chats"] = s["chats"][-MAX_CHAT // 2:]
    s["chats"].append({"ts": time.time(), "text": t, "answer": answer,
                       "entities": ents, "relations": len(rels)})
    _save(s)
    if writeback:
        kg_add(t)
    _audit("query", {"chars": len(t), "entities": len(ents),
                     "edges": len(retrieval["edges"])}, "agent turn")
    return {"ok": True, "answer": answer, "entities": ents,
            "edges": retrieval["edges"], "top_entities": top_names}


def set_persona(kind: str, text: str) -> Dict[str, Any]:
    k = "system" if str(kind).casefold().startswith("sys") else "user"
    t = str(text or "").strip()
    if len(t) < 3:
        return {"ok": False, "error": "persona too short"}
    s = _load()
    s["personas"][k] = t[:2000]
    _save(s)
    _audit("set_persona", {"kind": k})
    return {"ok": True, "kind": k, "text": s["personas"][k]}


def stats() -> Dict[str, Any]:
    s = _load()
    return {"version": VERSION, "license": LICENSE, "source": SOURCE,
            "stream": len(s["stream"]), "entities": len(s["entities"]),
            "kg_nodes": len(s["graph"]["nodes"]),
            "kg_edges": len(s["graph"]["edges"]),
            "chats": len(s["chats"]), "themes": themes(),
            "state": str(state_path())}


def check_view() -> str:
    g = stats()
    return (f"🧠 MEMARY {VERSION} [{LICENSE}]\n"
            f"   stream={g['stream']} entities={g['entities']} "
            f"kg={g['kg_nodes']}n/{g['kg_edges']}e chats={g['chats']}\n"
            f"   themes={g['themes']}\n   state={g['state']}\n   {_USAGE}")


def audit_tail(n: int = 20) -> List[str]:
    try:
        return audit_path().read_text(encoding="utf-8").splitlines()[-max(1, min(int(n), 100)):]
    except Exception:
        return []


def tool_memary(op: str = "check", text: str = "", limit: int = 10,
                kind: str = "system") -> str:
    """Registry tool `memary` — never raises."""
    o = str(op or "check").strip().casefold()
    try:
        if o in ("check", "status"):
            return check_view()
        if o == "stats":
            return json.dumps(stats(), indent=2, ensure_ascii=False)
        if o == "stream":
            rows = get_memory(limit)
            return "\n".join(f"  • {r['entity']} @{r['ts']:.0f}" for r in rows) if rows else "🧠 stream: khaali"
        if o in ("entities", "entity_store"):
            rows = entity_store(limit)
            return "\n".join(f"  • {r['entity']} count={r['count']} rel={r['relevance']}"
                             for r in rows) if rows else "🧠 entities: khaali"
        if o == "themes":
            return json.dumps(themes(limit), indent=2, ensure_ascii=False)
        if o == "timeline":
            rows = timeline(limit)
            return "\n".join("  " + r for r in rows) if rows else "🧠 timeline: khaali"
        if o == "kg":
            return json.dumps(kg_stats(limit), indent=2, ensure_ascii=False)[:12000]
        if o == "recursive":
            r = recursive_retrieval(text, 2)
            return json.dumps(r, indent=2, ensure_ascii=False)[:8000]
        if o == "multihop":
            r = multi_hop([x.strip() for x in text.split(",") if x.strip()], 2)
            return json.dumps(r, indent=2, ensure_ascii=False)[:8000]
        if o == "add":
            ents, rels = _extract(text)
            r = add_memory(ents, "tool")
            return "✅ " + json.dumps({**r, "entities": ents,
                                       "relations": len(rels)}, ensure_ascii=False)
        if o == "query":
            r = query(text)
            return ("✅ " + json.dumps(r, ensure_ascii=False)) if r.get("ok") else "❌ " + str(r.get("error"))
        if o == "context":
            return context(text, limit) or "🧠 context: khaali"
        if o == "summarize":
            return summarize(limit) or "🧠 summarize: kuch nahi"
        if o == "rewind":
            rows = rewind(limit)
            return json.dumps(rows, indent=2, ensure_ascii=False)[:8000] if rows else "🧠 rewind: khaali"
        if o == "persona":
            r = set_persona(kind, text)
            return ("✅ " + json.dumps(r, ensure_ascii=False)) if r.get("ok") else "❌ " + str(r.get("error"))
        if o == "audit":
            rows = audit_tail(limit)
            return "\n".join(rows) if rows else "🧠 audit: khaali"
        return "❌ " + _USAGE
    except Exception as exc:
        return "❌ memary %s: %s: %s" % (o, type(exc).__name__, str(exc)[:150])


def handle_memary_command(text: str, raw: str = ""):
    t = str(text or "").strip()
    parts = t.split(maxsplit=3)
    if not parts or parts[0].casefold() != "memary":
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = parts[2].strip() if len(parts) > 2 else ""
    extra = parts[3].strip() if len(parts) > 3 else ""
    if sub in ("", "check", "status"):
        return check_view()
    if sub == "stats":
        return tool_memary("stats")
    if sub in ("stream", "entities", "themes", "timeline", "kg", "rewind"):
        return tool_memary(sub, limit=int(rest) if rest.isdigit() else 10)
    if sub == "add":
        return tool_memary("add", text=rest + (" " + extra if extra else ""))
    if sub == "query":
        return tool_memary("query", text=rest + (" " + extra if extra else ""))
    if sub == "context":
        return tool_memary("context", text=rest, limit=int(extra) if extra.isdigit() else 5)
    if sub == "summarize":
        return tool_memary("summarize", limit=int(rest) if rest.isdigit() else 10)
    if sub == "persona":
        return tool_memary("persona", kind=rest, text=extra)
    if sub == "recursive":
        return tool_memary("recursive", text=rest)
    if sub == "multihop":
        return tool_memary("multihop", text=rest)
    if sub == "audit":
        return tool_memary("audit", limit=int(rest) if rest.isdigit() else 20)
    return "❌ " + _USAGE
