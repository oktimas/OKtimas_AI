"""Grepai integration for OKTIMAS (263 · yoanbernabeu/grepai) — code-intel.

Upstream : https://github.com/yoanbernabeu/grepai
License  : MIT
Tier     : native-offline
Ops      : demo | symbol_index | refs | ast_query | rewrite_plan | lsp_capabilities | code_search

What OKTIMAS does with it: Semantic Search & Call Graphs for AI Agents (100% Local) — symbol indexing, AST queries and code search.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'yoanbernabeu/grepai', 'name': 'Grepai', 'license': 'MIT', 'domain': 'code-intel', 'summary': 'Semantic Search & Call Graphs for AI Agents (100% Local) — symbol indexing, AST queries and code search.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 263, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/yoanbernabeu/grepai', 'stars': 1965, 'language': 'C', 'size_kb': 7362, 'default_branch': 'main', 'pushed_at': '2026-11-02T05:50:30Z', 'archived': False, 'w2': True, 'num': 10593}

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


def is_yoanbernabeu_grepai_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def yoanbernabeu_grepai_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def yoanbernabeu_grepai_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def yoanbernabeu_grepai_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def yoanbernabeu_grepai_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_yoanbernabeu_grepai_available", "yoanbernabeu_grepai_get_info",
    "yoanbernabeu_grepai_memory_add", "yoanbernabeu_grepai_memory_search", "yoanbernabeu_grepai_run",
]
