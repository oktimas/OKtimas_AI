"""Deepfolio integration for OKTIMAS (79 · AnotiaWang/deepfolio) — web-search.

Upstream : https://github.com/AnotiaWang/deepfolio
License  : unverified (unverified — see license_detail)
Tier     : native-offline
Ops      : demo | search_plan | result_normalize | answer_citations

What OKTIMAS does with it: AI deep-research agent that turns any question into a cited report: plans searches, reads real sources, verifies evidence. Self-hosted, multi-provider, Docker-ready. — search plans, result normalisation and citation checks.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'AnotiaWang/deepfolio', 'name': 'Deepfolio', 'license': 'unverified', 'domain': 'web-search', 'summary': 'AI deep-research agent that turns any question into a cited report: plans searches, reads real sources, verifies evidence. Self-hosted, multi-provider, Docker-ready. — search plans, result normalisation and citation checks.', 'extra_ops': [], 'license_verified': False, 'license_detail': 'no licence metadata and no LICENSE file', 'link_status': 'unknown', 'user_num': 79, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/AnotiaWang/deepfolio', 'stars': 2236, 'language': 'TypeScript', 'size_kb': 15117, 'default_branch': 'main', 'pushed_at': '2026-12-16T01:14:51Z', 'archived': False, 'w2': True, 'num': 10423}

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


def is_anotiawang_deepfolio_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def anotiawang_deepfolio_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def anotiawang_deepfolio_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def anotiawang_deepfolio_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def anotiawang_deepfolio_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_anotiawang_deepfolio_available", "anotiawang_deepfolio_get_info",
    "anotiawang_deepfolio_memory_add", "anotiawang_deepfolio_memory_search", "anotiawang_deepfolio_run",
]
