"""waybackurls integration for OKTIMAS (903/550) — attack-surface.

Upstream : https://github.com/tomnomnom/waybackurls
License  : unverified
Tier     : native-offline
Ops      : demo | dns_plan | scan_scope_check | asset_enum_plan

What OKTIMAS does with it: Fetch known URLs for a domain from the Wayback Machine.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 903, 'slug': 'tomnomnom/waybackurls', 'name': 'waybackurls', 'license': 'unverified', 'domain': 'attack-surface', 'summary': 'Fetch known URLs for a domain from the Wayback Machine.', 'extra_ops': ['dns_plan'], 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_tomnomnom_waybackurls_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def tomnomnom_waybackurls_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def tomnomnom_waybackurls_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def tomnomnom_waybackurls_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def tomnomnom_waybackurls_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_tomnomnom_waybackurls_available",
    "tomnomnom_waybackurls_get_info",
    "tomnomnom_waybackurls_memory_add",
    "tomnomnom_waybackurls_memory_search",
    "tomnomnom_waybackurls_run",
]
