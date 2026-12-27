"""outline-server integration for OKTIMAS (6367/550) — network-privacy.

Upstream : https://github.com/OutlineFoundation/outline-server
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | privacy_net_plan | dns_privacy_check | resolver_budget

What OKTIMAS does with it: outline-server (OutlineFoundation) — privacy network plan, DNS privacy check and resolver budget.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6367, 'slug': 'OutlineFoundation/outline-server', 'name': 'outline-server', 'license': 'Apache-2.0', 'domain': 'network-privacy', 'summary': 'outline-server (OutlineFoundation) — privacy network plan, DNS privacy check and resolver budget.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_outlinefoundation_outline_server_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def outlinefoundation_outline_server_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def outlinefoundation_outline_server_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def outlinefoundation_outline_server_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def outlinefoundation_outline_server_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_outlinefoundation_outline_server_available",
    "outlinefoundation_outline_server_get_info",
    "outlinefoundation_outline_server_memory_add",
    "outlinefoundation_outline_server_memory_search",
    "outlinefoundation_outline_server_run",
]
