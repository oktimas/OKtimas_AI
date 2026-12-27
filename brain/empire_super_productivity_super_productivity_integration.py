"""super-productivity integration for OKTIMAS (827/9727) — scheduling.

Upstream : https://github.com/super-productivity/super-productivity
License  : MIT
Tier     : native-offline
Ops      : demo | cron_check | schedule_plan | queue_plan | retry_policy

What OKTIMAS does with it: Super-productivity (johannesjo) — cron checks, schedule plans, queue plans and retry policy.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared impl modules; no upstream source is
copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'super-productivity/super-productivity', 'name': 'super-productivity', 'license': 'MIT', 'domain': 'scheduling', 'summary': 'Super-productivity (johannesjo) — cron checks, schedule plans, queue plans and retry policy.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT (clone from LICENSE)', 'license_source': 'repo_cards:clone', 'link_status': 'ok', 'user_num': 827, 'list_id': '1000', 'source': 'user-list-2026-12-16', 'flag': '', 'num': 9309, 'listed_as': 'johannesjo/super-productivity', 'renamed_upstream': True, 'url': 'https://github.com/super-productivity/super-productivity'}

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
    "license_source": SPEC.get("license_source", "none"),
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_super_productivity_super_productivity_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def super_productivity_super_productivity_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def super_productivity_super_productivity_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def super_productivity_super_productivity_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def super_productivity_super_productivity_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_super_productivity_super_productivity_available",
    "super_productivity_super_productivity_get_info",
    "super_productivity_super_productivity_memory_add",
    "super_productivity_super_productivity_memory_search",
    "super_productivity_super_productivity_run",
]
