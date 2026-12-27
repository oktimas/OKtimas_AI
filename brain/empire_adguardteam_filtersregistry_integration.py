"""AdguardTeam/demo-filters integration for OKTIMAS (7032/550) — dns-proxy.

Upstream : https://github.com/AdguardTeam/FiltersRegistry
License  : LGPL-3.0
Tier     : native-offline
Ops      : demo | proxy_plan | tunnel_plan | tls_plan

What OKTIMAS does with it: Demo Filters (AdguardTeam) — filtering/resolver plans, blocklist checks and cache budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7032, 'slug': 'AdguardTeam/FiltersRegistry', 'name': 'AdguardTeam/demo-filters', 'license': 'LGPL-3.0', 'domain': 'dns-proxy', 'summary': 'Demo Filters (AdguardTeam) — filtering/resolver plans, blocklist checks and cache budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'LGPL-3.0 (read from LICENSE)'}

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


def is_adguardteam_filtersregistry_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def adguardteam_filtersregistry_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def adguardteam_filtersregistry_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def adguardteam_filtersregistry_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def adguardteam_filtersregistry_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_adguardteam_filtersregistry_available",
    "adguardteam_filtersregistry_get_info",
    "adguardteam_filtersregistry_memory_add",
    "adguardteam_filtersregistry_memory_search",
    "adguardteam_filtersregistry_run",
]
