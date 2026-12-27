"""MCP Memory Server — brain/mcp_memory_server.py

Feature adopted: modelcontextprotocol/servers (**dual MIT / Apache-2.0**,
LICENSE verbatim + ORIGIN.md in `external/mcp_servers/`). The official memory
server is a local knowledge graph exposed as 9 MCP tools. OKTIMAS already has
`brain/mcp_servers_layer.py` (generic server registry) and `brain/mcp_layer.py`
(context/resources/tools/sessions) — this module **extends** them with the
missing memory server instead of duplicating the MCP plumbing.

9 tools (upstream `src/memory`):
  create_entities / create_relations / add_observations / delete_entities /
  delete_observations / delete_relations / read_graph / search_nodes /
  find_paths

House port: stdlib-only, offline, JSON graph with atomic writes, shared audit,
no npm/TypeScript server process.
"""
from __future__ import annotations

import json
import os
import time
from collections import deque
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

VERSION = "1.0.0-oktimas-port"
SOURCE = "https://github.com/modelcontextprotocol/servers/tree/main/src/memory"
LICENSE = "MIT/Apache-2.0"

_DATA_DIR = Path(__file__).resolve().parent / "data"
_STATE_DEFAULT = _DATA_DIR / "mcp_memory_graph.json"
_AUDIT_DEFAULT = _DATA_DIR / "mcp_memory_audit.jsonl"

MAX_ENTITIES = 5000
MAX_RELATIONS = 20000
MAX_PATH_DEPTH = 4

_USAGE = ("mcpmem: check | stats | graph | entities | relations | "
          "add_entity <name> [type] [obs-csv] | relate <from> <rel> <to> | "
          "observe <name> <text> | search <query> | paths <from> <to> | "
          "delete_entity <name> | audit [n]")


def graph_path() -> Path:
    p = os.environ.get("OKTIMAS_MCP_MEMORY_GRAPH")
    return Path(p) if p else _STATE_DEFAULT


def audit_path() -> Path:
    p = os.environ.get("OKTIMAS_MCP_MEMORY_AUDIT")
    return Path(p) if p else _AUDIT_DEFAULT


def _blank() -> Dict[str, Any]:
    return {"entities": {}, "relations": []}


def _load() -> Dict[str, Any]:
    try:
        g = json.loads(graph_path().read_text(encoding="utf-8"))
        if not isinstance(g, dict):
            raise ValueError("graph is not an object")
    except Exception:
        g = _blank()
    g.setdefault("entities", {})
    g.setdefault("relations", [])
    return g


def _save(g: Dict[str, Any]) -> None:
    p = graph_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(json.dumps(g, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, p)


def _audit(op: str, args: Dict[str, Any], detail: str = "") -> None:
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(), "hassan").record(
            tool="mcp_memory", arguments=args, decision="ok", status="ok",
            risk="low", detail=detail)
    except Exception:
        pass


def _parse(value: Any) -> Any:
    if isinstance(value, str):
        try:
            return json.loads(value)
        except Exception:
            return []
    return value or []


# ─────────────────────────────────────────────────────────────────────────────
# 9 MCP memory tools
# ─────────────────────────────────────────────────────────────────────────────
def create_entities(entities: Any) -> Dict[str, Any]:
    if isinstance(entities, str) and entities.strip() and not _parse(entities):
        return {"ok": False, "error": "invalid JSON entities"}
    items = _parse(entities)
    if not isinstance(items, list):
        return {"ok": False, "error": "entities must be a list"}
    g = _load()
    made, skipped = 0, 0
    for item in items:
        if not isinstance(item, dict):
            skipped += 1
            continue
        name = str(item.get("name", "")).strip()
        if not name or len(g["entities"]) >= MAX_ENTITIES:
            skipped += 1
            continue
        if name in g["entities"]:
            skipped += 1
            continue
        g["entities"][name] = {
            "name": name, "entityType": str(item.get("entityType", "concept"))[:80],
            "observations": [str(x) for x in (item.get("observations") or [])][:100],
            "created": time.time(),
        }
        made += 1
    _save(g)
    _audit("create_entities", {"created": made, "skipped": skipped})
    return {"ok": True, "created": made, "skipped": skipped}


def create_relations(relations: Any) -> Dict[str, Any]:
    items = _parse(relations)
    if not isinstance(items, list):
        return {"ok": False, "error": "relations must be a list"}
    g = _load()
    made = 0
    for item in items:
        if not isinstance(item, dict):
            continue
        src = str(item.get("from", "")).strip()
        dst = str(item.get("to", "")).strip()
        rel = str(item.get("relationType", "")).strip()
        if not src or not dst or not rel:
            continue
        for name in (src, dst):  # upstream auto-creates missing endpoints
            g["entities"].setdefault(name, {"name": name, "entityType": "concept",
                                            "observations": [], "created": time.time()})
        key = (src, dst, rel)
        exists = any((e.get("from"), e.get("to"), e.get("relationType")) == key
                     for e in g["relations"])
        if not exists and len(g["relations"]) < MAX_RELATIONS:
            g["relations"].append({"from": src, "to": dst,
                                   "relationType": rel, "ts": time.time()})
            made += 1
    _save(g)
    _audit("create_relations", {"created": made})
    return {"ok": True, "created": made}


def add_observations(observations: Any) -> Dict[str, Any]:
    items = _parse(observations)
    if not isinstance(items, list):
        return {"ok": False, "error": "observations must be a list"}
    g = _load()
    added, missing = 0, []
    for item in items:
        if not isinstance(item, dict):
            continue
        name = str(item.get("entityName", "")).strip()
        ent = g["entities"].get(name)
        if not ent:
            missing.append(name)
            continue
        for text in (item.get("contents") or []):
            text = str(text).strip()
            if text and text not in ent["observations"]:
                ent["observations"].append(text[:1000])
                added += 1
    _save(g)
    _audit("add_observations", {"added": added, "missing": missing})
    return {"ok": True, "added": added, "missing": missing}


def delete_entities(names: Any) -> Dict[str, Any]:
    items = _parse(names)
    g = _load()
    removed = 0
    for name in items:
        name = str(name).strip()
        if name in g["entities"]:
            g["entities"].pop(name)
            removed += 1
    g["relations"] = [e for e in g["relations"]
                      if e.get("from") not in items and e.get("to") not in items]
    _save(g)
    _audit("delete_entities", {"removed": removed})
    return {"ok": True, "removed": removed}


def delete_observations(deletions: Any) -> Dict[str, Any]:
    items = _parse(deletions)
    g = _load()
    removed = 0
    for item in items:
        if not isinstance(item, dict):
            continue
        ent = g["entities"].get(str(item.get("entityName", "")))
        if not ent:
            continue
        targets = {str(x) for x in (item.get("observations") or [])}
        before = len(ent["observations"])
        ent["observations"] = [o for o in ent["observations"] if o not in targets]
        removed += before - len(ent["observations"])
    _save(g)
    _audit("delete_observations", {"removed": removed})
    return {"ok": True, "removed": removed}


def delete_relations(relations: Any) -> Dict[str, Any]:
    items = _parse(relations)
    g = _load()
    keys = set()
    for item in items:
        if isinstance(item, dict):
            keys.add((str(item.get("from", "")), str(item.get("to", "")),
                      str(item.get("relationType", ""))))
    before = len(g["relations"])
    g["relations"] = [e for e in g["relations"]
                      if (e.get("from"), e.get("to"), e.get("relationType")) not in keys]
    _save(g)
    _audit("delete_relations", {"removed": before - len(g["relations"])})
    return {"ok": True, "removed": before - len(g["relations"])}


def read_graph() -> Dict[str, Any]:
    return _load()


def search_nodes(query: str) -> Dict[str, Any]:
    s = str(query or "").strip().casefold()
    g = _load()
    if not s:
        return {"entities": [], "relations": []}
    names = [n for n, e in g["entities"].items()
             if s in n.casefold() or s in str(e.get("entityType", "")).casefold()
             or any(s in o.casefold() for o in e.get("observations", []))]
    nameset = set(names)
    edges = [e for e in g["relations"]
             if e.get("from") in nameset or e.get("to") in nameset]
    return {"entities": [g["entities"][n] for n in names],
            "relations": edges}


def find_paths(source: str, target: str) -> Dict[str, Any]:
    """BFS path up to MAX_PATH_DEPTH hops (upstream find_paths)."""
    g = _load()
    src, dst = str(source or "").strip(), str(target or "").strip()
    if src not in g["entities"] or dst not in g["entities"]:
        return {"paths": [], "error": "unknown entity"}
    adj: Dict[str, List[tuple]] = {}
    for e in g["relations"]:
        adj.setdefault(e["from"], []).append((e["to"], e["relationType"]))
        adj.setdefault(e["to"], []).append((e["from"], e["relationType"]))
    paths: List[List[Dict[str, str]]] = []
    queue = deque([(src, [])])
    seen = {src}
    while queue:
        node, path = queue.popleft()
        if len(path) >= MAX_PATH_DEPTH:
            continue
        for nxt, rel in adj.get(node, []):
            step = {"from": node, "to": nxt, "relationType": rel}
            newpath = path + [step]
            if nxt == dst:
                paths.append(newpath)
                continue
            if nxt not in seen:
                seen.add(nxt)
                queue.append((nxt, newpath))
    return {"paths": paths[:20], "count": len(paths)}


# ─────────────────────────────────────────────────────────────────────────────
# registry bridge — extend brain.mcp_servers_layer.BUILTIN_SERVERS
# ─────────────────────────────────────────────────────────────────────────────
def _srv_create_entities(args: str = "") -> Dict[str, Any]:
    return create_entities(args)


def _srv_create_relations(args: str = "") -> Dict[str, Any]:
    return create_relations(args)


def _srv_add_observations(args: str = "") -> Dict[str, Any]:
    return add_observations(args)


def _srv_delete_entities(args: str = "") -> Dict[str, Any]:
    return delete_entities(args)


def _srv_delete_observations(args: str = "") -> Dict[str, Any]:
    return delete_observations(args)


def _srv_delete_relations(args: str = "") -> Dict[str, Any]:
    return delete_relations(args)


def _srv_read_graph(args: str = "") -> Dict[str, Any]:
    return read_graph()


def _srv_search_nodes(args: str = "") -> Dict[str, Any]:
    return search_nodes(args)


def _srv_find_paths(args: str = "") -> Dict[str, Any]:
    payload = _parse(args)
    if isinstance(payload, dict):
        return find_paths(payload.get("from", ""), payload.get("to", ""))
    parts = str(args or "").split()
    return find_paths(parts[0] if parts else "", parts[1] if len(parts) > 1 else "")


MEMORY_SERVERS: Dict[str, Dict[str, Any]] = {
    "memory_create_entities": {"description": "Create graph entities (MCP memory server)", "fn": _srv_create_entities},
    "memory_create_relations": {"description": "Create graph relations", "fn": _srv_create_relations},
    "memory_add_observations": {"description": "Add observations to entities", "fn": _srv_add_observations},
    "memory_delete_entities": {"description": "Delete entities + their edges", "fn": _srv_delete_entities},
    "memory_delete_observations": {"description": "Delete selected observations", "fn": _srv_delete_observations},
    "memory_delete_relations": {"description": "Delete selected relations", "fn": _srv_delete_relations},
    "memory_read_graph": {"description": "Read the full knowledge graph", "fn": _srv_read_graph},
    "memory_search_nodes": {"description": "Search nodes by name/type/observation", "fn": _srv_search_nodes},
    "memory_find_paths": {"description": "Find paths between two entities", "fn": _srv_find_paths},
}


def register_into(target: Optional[Dict[str, Dict[str, Any]]] = None) -> int:
    """Register the 9 tools into the existing MCP server registry."""
    if target is None:
        from brain.mcp_servers_layer import BUILTIN_SERVERS as target  # type: ignore
    added = 0
    for name, spec in MEMORY_SERVERS.items():
        if name not in target:
            target[name] = spec
            added += 1
    return added


def stats() -> Dict[str, Any]:
    g = _load()
    return {"version": VERSION, "license": LICENSE, "source": SOURCE,
            "entities": len(g["entities"]), "relations": len(g["relations"]),
            "tools": len(MEMORY_SERVERS), "graph": str(graph_path())}


def check_view() -> str:
    g = stats()
    return (f"🧠 MCP MEMORY {VERSION} [{LICENSE}]\n"
            f"   entities={g['entities']} relations={g['relations']} "
            f"tools={g['tools']}\n   graph={g['graph']}\n   {_USAGE}")


def tool_mcp_memory(op: str = "check", query: str = "", payload: str = "",
                    source: str = "", target: str = "") -> str:
    """Registry tool `mcp_memory` — never raises."""
    o = str(op or "check").strip().casefold()
    try:
        if o in ("check", "status"):
            return check_view()
        if o == "stats":
            return json.dumps(stats(), indent=2, ensure_ascii=False)
        if o in ("create_entities", "entities"):
            return json.dumps(create_entities(payload), ensure_ascii=False)
        if o in ("create_relations", "relations"):
            return json.dumps(create_relations(payload), ensure_ascii=False)
        if o == "add_observations":
            return json.dumps(add_observations(payload), ensure_ascii=False)
        if o == "delete_entities":
            return json.dumps(delete_entities(payload), ensure_ascii=False)
        if o == "delete_observations":
            return json.dumps(delete_observations(payload), ensure_ascii=False)
        if o == "delete_relations":
            return json.dumps(delete_relations(payload), ensure_ascii=False)
        if o == "read_graph":
            return json.dumps(read_graph(), indent=2, ensure_ascii=False)[:12000]
        if o == "search_nodes":
            r = search_nodes(query or payload)
            return json.dumps(r, indent=2, ensure_ascii=False)[:8000]
        if o == "find_paths":
            return json.dumps(find_paths(source, target), indent=2, ensure_ascii=False)[:8000]
        if o == "tools":
            return json.dumps({k: v["description"] for k, v in MEMORY_SERVERS.items()},
                              indent=2, ensure_ascii=False)
        return "❌ " + _USAGE
    except Exception as exc:
        return "❌ mcp_memory %s: %s: %s" % (o, type(exc).__name__, str(exc)[:150])


def handle_mcp_memory_command(text: str, raw: str = ""):
    t = str(text or "").strip()
    parts = t.split(maxsplit=4)
    if not parts or parts[0].casefold() != "mcpmem":
        return None
    sub = parts[1].casefold() if len(parts) > 1 else ""
    rest = parts[2].strip() if len(parts) > 2 else ""
    extra = parts[3].strip() if len(parts) > 3 else ""
    more = parts[4].strip() if len(parts) > 4 else ""
    if sub in ("", "check", "status"):
        return check_view()
    if sub == "stats":
        return tool_mcp_memory("stats")
    if sub == "graph":
        return tool_mcp_memory("read_graph")
    if sub == "entities":
        return tool_mcp_memory("search_nodes", query=rest or extra)
    if sub == "relations":
        return tool_mcp_memory("read_graph")
    if sub == "add_entity":
        obs = [x for x in more.split(",") if x.strip()] if more else []
        return tool_mcp_memory("create_entities", payload=json.dumps(
            [{"name": rest, "entityType": extra or "concept", "observations": obs}]))
    if sub == "relate":
        return tool_mcp_memory("create_relations", payload=json.dumps(
            [{"from": rest, "to": more or extra, "relationType": extra if more else "related_to"}]))
    if sub == "observe":
        return tool_mcp_memory("add_observations", payload=json.dumps(
            [{"entityName": rest, "contents": [" ".join(x for x in (extra, more) if x)]}]))
    if sub == "search":
        return tool_mcp_memory("search_nodes", query=rest)
    if sub == "paths":
        return tool_mcp_memory("find_paths", source=rest, target=extra)
    if sub == "delete_entity":
        return tool_mcp_memory("delete_entities", payload=json.dumps([rest]))
    if sub == "audit":
        return "🧠 audit: " + audit_path().name
    return "❌ " + _USAGE
