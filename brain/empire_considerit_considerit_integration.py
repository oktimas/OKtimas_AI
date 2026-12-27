"""considerit integration for OKTIMAS (5109/550) — civic-tech.

Upstream : https://github.com/considerit/considerit
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | civic_plan | participation_check | community_budget

What OKTIMAS does with it: Considerit (considerit) — participation platform plans, integrity checks and community capacity budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5109, 'slug': 'considerit/considerit', 'name': 'considerit', 'license': 'AGPL-3.0', 'domain': 'civic-tech', 'summary': 'Considerit (considerit) — participation platform plans, integrity checks and community capacity budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'AGPL-3.0 (read from COPYING)'}

SLUG = SPEC["slug"]
SLUG_ID = _er.slug_of(SPEC)
INFO = {
    "name": SPEC["name"],
    "slug": SLUG,
    "url": "https://github.com/" + SLUG,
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
}


def is_considerit_considerit_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def considerit_considerit_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def considerit_considerit_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def considerit_considerit_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def considerit_considerit_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_considerit_considerit_available",
    "considerit_considerit_get_info",
    "considerit_considerit_memory_add",
    "considerit_considerit_memory_search",
    "considerit_considerit_run",
]
