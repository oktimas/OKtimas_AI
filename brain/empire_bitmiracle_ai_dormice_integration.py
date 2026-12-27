"""Dormice integration for OKTIMAS (292 · BitMiracle-AI/Dormice) — sandbox-runtime.

Upstream : https://github.com/BitMiracle-AI/Dormice
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | sandbox_plan | isolation_check | exec_plan | mount_policy | egress_policy

What OKTIMAS does with it: The SQLite of agent sandboxes — self-hosted, E2B-compatible. One machine, sandboxes that live forever, idle costs nothing. — sandbox isolation plans, egress checks and execution budgets.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'BitMiracle-AI/Dormice', 'name': 'Dormice', 'license': 'Apache-2.0', 'domain': 'sandbox-runtime', 'summary': 'The SQLite of agent sandboxes — self-hosted, E2B-compatible. One machine, sandboxes that live forever, idle costs nothing. — sandbox isolation plans, egress checks and execution budgets.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'Apache License 2.0', 'link_status': 'ok', 'user_num': 292, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/BitMiracle-AI/Dormice', 'stars': 1942, 'language': 'TypeScript', 'size_kb': 3059, 'default_branch': 'main', 'pushed_at': '2026-11-12T05:12:53Z', 'archived': False, 'w2': True, 'num': 10620}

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


def is_bitmiracle_ai_dormice_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def bitmiracle_ai_dormice_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def bitmiracle_ai_dormice_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def bitmiracle_ai_dormice_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def bitmiracle_ai_dormice_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_bitmiracle_ai_dormice_available", "bitmiracle_ai_dormice_get_info",
    "bitmiracle_ai_dormice_memory_add", "bitmiracle_ai_dormice_memory_search", "bitmiracle_ai_dormice_run",
]
