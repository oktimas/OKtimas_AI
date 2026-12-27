"""onionshare/onionshare integration for OKTIMAS (9030/550) — network-privacy.

Upstream : https://github.com/onionshare/onionshare
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | privacy_net_plan | dns_privacy_check | resolver_budget

What OKTIMAS does with it: onionshare (onionshare) — privacy-network plans, resolver checks and anonymity budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9030, 'slug': 'onionshare/onionshare', 'name': 'onionshare/onionshare', 'license': 'GPL-3.0', 'domain': 'network-privacy', 'summary': 'onionshare (onionshare) — privacy-network plans, resolver checks and anonymity budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GPL-3.0 (read from LICENSE.txt)'}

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


def is_onionshare_onionshare_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def onionshare_onionshare_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def onionshare_onionshare_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def onionshare_onionshare_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def onionshare_onionshare_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_onionshare_onionshare_available",
    "onionshare_onionshare_get_info",
    "onionshare_onionshare_memory_add",
    "onionshare_onionshare_memory_search",
    "onionshare_onionshare_run",
]
