"""Flyctl integration for OKTIMAS (479 · superfly/flyctl) — self-hosting.

Upstream : https://github.com/superfly/flyctl
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | deploy_plan | service_catalog | rollback_plan

What OKTIMAS does with it: Fly CLI - Ship any app or agent to Fly.io in minutes. — deploy plans, service catalogs and rollback plans.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'superfly/flyctl', 'name': 'Flyctl', 'license': 'Apache-2.0', 'domain': 'self-hosting', 'summary': 'Fly CLI - Ship any app or agent to Fly.io in minutes. — deploy plans, service catalogs and rollback plans.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'Apache License 2.0', 'link_status': 'ok', 'user_num': 479, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/superfly/flyctl', 'stars': 1731, 'language': 'Go', 'size_kb': 72599, 'default_branch': 'master', 'pushed_at': '2026-12-20T03:23:14Z', 'archived': False, 'w2': True, 'num': 10800}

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


def is_superfly_flyctl_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def superfly_flyctl_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def superfly_flyctl_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def superfly_flyctl_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def superfly_flyctl_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_superfly_flyctl_available", "superfly_flyctl_get_info",
    "superfly_flyctl_memory_add", "superfly_flyctl_memory_search", "superfly_flyctl_run",
]
