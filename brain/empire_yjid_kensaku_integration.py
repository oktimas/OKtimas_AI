"""Kensaku integration for OKTIMAS (134 · yjid/kensaku) — search-engine.

Upstream : https://github.com/yjid/kensaku
License  : MIT
Tier     : native-offline
Ops      : demo | se_index_plan | se_index_check | se_index_budget | se_query_matrix

What OKTIMAS does with it: Search inside documents, code, and even screenshots - instantly and locally. A free, open-source file launcher with OCR, semantic search, and MCP agent access. — index plans, query matrices and budget checks.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'yjid/kensaku', 'name': 'Kensaku', 'license': 'MIT', 'domain': 'search-engine', 'summary': 'Search inside documents, code, and even screenshots - instantly and locally. A free, open-source file launcher with OCR, semantic search, and MCP agent access. — index plans, query matrices and budget checks.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 134, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/yjid/kensaku', 'stars': 2164, 'language': 'Rust', 'size_kb': 13125, 'default_branch': 'master', 'pushed_at': '2026-12-20T13:10:08Z', 'archived': False, 'w2': True, 'num': 10473}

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


def is_yjid_kensaku_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def yjid_kensaku_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def yjid_kensaku_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def yjid_kensaku_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def yjid_kensaku_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_yjid_kensaku_available", "yjid_kensaku_get_info",
    "yjid_kensaku_memory_add", "yjid_kensaku_memory_search", "yjid_kensaku_run",
]
