"""Lat Md integration for OKTIMAS (158 · vercel-labs/lat.md) — code-intel.

Upstream : https://github.com/vercel-labs/lat.md
License  : MIT
Tier     : native-offline
Ops      : demo | symbol_index | refs | ast_query | rewrite_plan | lsp_capabilities | code_search

What OKTIMAS does with it: Agent Lattice: a knowledge graph for your codebase, written in markdown. — symbol indexing, AST queries and code search.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'vercel-labs/lat.md', 'name': 'Lat Md', 'license': 'MIT', 'domain': 'code-intel', 'summary': 'Agent Lattice: a knowledge graph for your codebase, written in markdown. — symbol indexing, AST queries and code search.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 158, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/vercel-labs/lat.md', 'stars': 2122, 'language': 'TypeScript', 'size_kb': 9469, 'default_branch': 'main', 'pushed_at': '2026-12-14T21:44:03Z', 'archived': False, 'w2': True, 'num': 10491}

SLUG = SPEC["slug"]
SLUG_ID = _er.slug_of(SPEC)
INFO = {
    "name": SPEC["name"],
    "slug": SLUG,
    "url": SPEC.get("url", ""),
    "license": SPEC["license"],
    "domain": SPEC["domain"],
    "tier": "native-offline",
    "offline": True,
    "available": True,
    "ops": _er.ops_of(SPEC),
    "summary": SPEC["summary"],
    "memory_namespace": SLUG_ID,
    "link_status": SPEC.get("link_status", "unchecked"),
    "license_verified": SPEC.get("license_verified", False),
    "license_detail": SPEC.get("license_detail", ""),
    "stars": SPEC.get("stars", 0),
    "language": SPEC.get("language", ""),
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_vercel_labs_lat_md_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def vercel_labs_lat_md_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def vercel_labs_lat_md_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def vercel_labs_lat_md_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def vercel_labs_lat_md_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_vercel_labs_lat_md_available", "vercel_labs_lat_md_get_info",
    "vercel_labs_lat_md_memory_add", "vercel_labs_lat_md_memory_search", "vercel_labs_lat_md_run",
]
