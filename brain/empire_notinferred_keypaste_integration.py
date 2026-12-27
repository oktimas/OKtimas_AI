"""Keypaste integration for OKTIMAS (284 · notinferred/keypaste) — secrets-privacy.

Upstream : https://github.com/notinferred/keypaste
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | vault_plan | vault_check | secret_rotation_budget

What OKTIMAS does with it: Open-source local secrets manager on a KeePass (KDBX) file: run apps without .env files, and AI agents get a secret only when you approve it or a rule you set allows it. — vault plans, checks and rotation budgets.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'notinferred/keypaste', 'name': 'Keypaste', 'license': 'AGPL-3.0', 'domain': 'secrets-privacy', 'summary': 'Open-source local secrets manager on a KeePass (KDBX) file: run apps without .env files, and AI agents get a secret only when you approve it or a rule you set allows it. — vault plans, checks and rotation budgets.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'GNU Affero General Public License v3.0', 'link_status': 'ok', 'user_num': 284, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/notinferred/keypaste', 'stars': 1989, 'language': 'C#', 'size_kb': 40679, 'default_branch': 'main', 'pushed_at': '2026-12-20T12:23:52Z', 'archived': False, 'w2': True, 'num': 10612}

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


def is_notinferred_keypaste_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def notinferred_keypaste_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def notinferred_keypaste_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def notinferred_keypaste_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def notinferred_keypaste_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_notinferred_keypaste_available", "notinferred_keypaste_get_info",
    "notinferred_keypaste_memory_add", "notinferred_keypaste_memory_search", "notinferred_keypaste_run",
]
