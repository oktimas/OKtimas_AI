"""Graph of Thoughts (spcl/graph-of-thoughts) — OKTIMAS-name compatibility module.

Repo #3 of the 550-repo programme.  The full implementation lives in the empire
layer (`brain.empire_spcl_graph_of_thoughts_integration`); this module exposes the
same capability under the plain `<name>_integration` naming convention that older
OKTIMAS tests and callers expect.

License: BSD-3-Clause (upstream). House implementation — no upstream source copied.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = next((s for s in _er.specs() if s["slug"].lower() == "spcl/graph-of-thoughts"), None)
SLUG = "spcl/graph-of-thoughts"
SLUG_ID = _er.slug_of(SPEC) if SPEC else "spcl_graph_of_thoughts"

INFO = {
    "name": "Graph of Thoughts",
    "slug": SLUG,
    "url": "https://github.com/spcl/graph-of-thoughts",
    "license": "BSD-3-Clause",
    "domain": "reasoning",
    "tier": "native-offline",
    "offline": True,
    "available": SPEC is not None,
    "ops": _er.ops_of(SPEC) if SPEC else ["demo", "got_ops", "aggregate", "score"],
    "memory_namespace": SLUG_ID,
}


def is_graph_of_thoughts_available() -> bool:
    """Native offline implementation is available whenever the manifest row exists."""
    return SPEC is not None


def graph_of_thoughts_get_info() -> dict:
    """Discovery payload."""
    return dict(INFO)


def graph_of_thoughts_memory_add(text: str, namespace: str = "") -> str:
    """Store a thought graph / result in the OKTIMAS memory layer."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def graph_of_thoughts_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored thought graphs."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def graph_of_operations(thoughts: list | None = None) -> dict:
    """GoT operation set for the supplied thoughts (merge / refine / score)."""
    if SPEC is None:
        return {"ok": False, "error": "manifest row missing"}
    return _er.run_op(SPEC, "got_ops", thoughts=thoughts or [])


def graph_of_thoughts_run(op: str = "demo", **kwargs) -> dict:
    """Any capability: demo | got_ops | aggregate | score | vote | compress."""
    if SPEC is None:
        return {"ok": False, "slug": SLUG, "error": "manifest row missing"}
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "INFO",
    "SLUG",
    "is_graph_of_thoughts_available",
    "graph_of_thoughts_get_info",
    "graph_of_thoughts_memory_add",
    "graph_of_thoughts_memory_search",
    "graph_of_operations",
    "graph_of_thoughts_run",
]
