"""OpenCTI — threat-intelligence GraphQL contract (repo #473).

Upstream: https://github.com/OpenCTI-Platform/opencti
License: **NOASSERTION on GitHub API (OpenCTI uses Apache-2.0 in-tree)** —
verified 2026-12-10. To stay safe, no OpenCTI code is copied; this module is an
independent implementation of the public GraphQL query/response contract.

Ops (offline, deterministic)
    graphql_query(entity, limit, search)   build a list-entities query
    normalize_node(node)                   STIX-like entity -> compact record
    info()

Safety
    * Fully offline; no token/server needed here.
    * Errors -> {"ok": False}; never raises into the loop.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List

REPO = "https://github.com/OpenCTI-Platform/opencti"
LICENSE = "NOASSERTION (in-tree Apache-2.0); independent client"
ENTITIES = ("Indicator", "Malware", "Report", "AttackPattern", "ThreatActor",
            "Observable", "Incident", "Campaign")


def _text(value: Any, limit: int = 500) -> str:
    s = "" if value is None else str(value)
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    return s.strip()[:limit]


def graphql_query(entity: str = "Indicator", limit: int = 25,
                  search: str = "") -> Dict[str, Any]:
    """Build an OpenCTI GraphQL list query (offline)."""
    name = _text(entity, 40)
    if name not in ENTITIES:
        return {"ok": False, "error": f"entity must be one of {ENTITIES}"}
    try:
        cap = max(1, min(int(limit or 25), 100))
    except Exception:
        return {"ok": False, "error": "limit must be an integer"}
    search_clause = ""
    if search:
        search_clause = f', filters: [{{ key: ["name"], values: ["{_text(search, 120)}"] }}]'
    query = (
        "{ %ss(first: %d%s) { edges { node { id entity_type name description "
        "confidence created_at } } } }" % (name, cap, search_clause)
    )
    return {"ok": True, "query": query, "entity": name, "limit": cap,
            "endpoint": "/graphql"}


def normalize_node(node: Any) -> Dict[str, Any]:
    """Normalize an OpenCTI entity node (offline)."""
    if not isinstance(node, dict):
        raise ValueError("node must be a mapping")
    data = node.get("node") if isinstance(node.get("node"), dict) else node
    return {
        "id": _text(data.get("id"), 80),
        "entity_type": _text(data.get("entity_type"), 60),
        "name": _text(data.get("name"), 400),
        "description": _text(data.get("description"), 1000),
        "confidence": int(data.get("confidence") or 0),
        "created_at": _text(data.get("created_at"), 40),
    }


def normalize_edges(edges: Any) -> Dict[str, Any]:
    """Normalize a list of GraphQL edges (offline)."""
    if not isinstance(edges, (list, tuple)):
        return {"ok": False, "error": "edges must be a list"}
    rows: List[Dict[str, Any]] = []
    for edge in edges:
        try:
            rows.append(normalize_node(edge))
        except Exception:
            continue
    return {"ok": True, "count": len(rows), "nodes": rows}


def info() -> Dict[str, Any]:
    return {
        "number": 473,
        "name": "OpenCTI",
        "repo": REPO,
        "license": LICENSE,
        "license_verified": "GitHub API NOASSERTION 2026-12-10; independent client, no code copied",
        "available": True,
        "package": None,
        "offline": True,
        "ops": ["graphql_query", "normalize_node", "normalize_edges", "info"],
        "native_tools": ["opencti_query", "opencti_node", "opencti_info"],
        "entities": list(ENTITIES),
        "note": "independent GraphQL-contract implementation",
    }


def tool_query(entity: str = "Indicator", limit: int = 25, search: str = "") -> Dict[str, Any]:
    return graphql_query(entity, limit, search)


def tool_node(node: Any) -> Dict[str, Any]:
    try:
        return {"ok": True, "node": normalize_node(node)}
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def tool_info() -> Dict[str, Any]:
    return info()


__all__ = ["REPO", "LICENSE", "ENTITIES", "graphql_query", "normalize_node",
           "normalize_edges", "info", "tool_query", "tool_node", "tool_info"]
