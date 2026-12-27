"""Knock Go integration for OKTIMAS (7493/550) — messaging.

Upstream : https://github.com/knocklabs/knock-go
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | topology_plan | delivery_plan

What OKTIMAS does with it: Knock Go (knocklabs) — topology planning and delivery-guarantee checks.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7493, 'slug': 'knocklabs/knock-go', 'name': 'Knock Go', 'license': 'Apache-2.0', 'domain': 'messaging', 'summary': 'Knock Go (knocklabs) — topology planning and delivery-guarantee checks.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_knocklabs_knock_go_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def knocklabs_knock_go_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def knocklabs_knock_go_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def knocklabs_knock_go_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def knocklabs_knock_go_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_knocklabs_knock_go_available",
    "knocklabs_knock_go_get_info",
    "knocklabs_knock_go_memory_add",
    "knocklabs_knock_go_memory_search",
    "knocklabs_knock_go_run",
]
