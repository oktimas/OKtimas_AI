"""Univer Workspace integration for OKTIMAS (94 · dream-num/univer-workspace) — office-docs.

Upstream : https://github.com/dream-num/univer-workspace
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | doc_plan | doc_structure_check | doc_export_budget | doc_field_matrix

What OKTIMAS does with it: Manage the Office content your agents create. An open-source, self-hosted workspace where people and AI agents edit, collaborate, and review changes. Built with Univer Office SDK. — document plans, structure checks and export budgets.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'dream-num/univer-workspace', 'name': 'Univer Workspace', 'license': 'Apache-2.0', 'domain': 'office-docs', 'summary': 'Manage the Office content your agents create. An open-source, self-hosted workspace where people and AI agents edit, collaborate, and review changes. Built with Univer Office SDK. — document plans, structure checks and export budgets.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'Apache License 2.0', 'link_status': 'ok', 'user_num': 94, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/dream-num/univer-workspace', 'stars': 2207, 'language': 'TypeScript', 'size_kb': 32756, 'default_branch': 'main', 'pushed_at': '2026-12-19T10:37:05Z', 'archived': False, 'w2': True, 'num': 10435}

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


def is_dream_num_univer_workspace_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def dream_num_univer_workspace_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def dream_num_univer_workspace_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def dream_num_univer_workspace_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def dream_num_univer_workspace_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_dream_num_univer_workspace_available", "dream_num_univer_workspace_get_info",
    "dream_num_univer_workspace_memory_add", "dream_num_univer_workspace_memory_search", "dream_num_univer_workspace_run",
]
