"""nekoray integration for OKTIMAS (4796/550) — vpn-tunnel.

Upstream : https://github.com/MatsuriDayo/nekoray
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | tunnel_plan | tunnel_check | tunnel_budget

What OKTIMAS does with it: Nekoray (MatsuriDayo) — tunnel/VPN deployment plans, peer-config checks and throughput budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4796, 'slug': 'MatsuriDayo/nekoray', 'name': 'nekoray', 'license': 'GPL-3.0', 'domain': 'vpn-tunnel', 'summary': 'Nekoray (MatsuriDayo) — tunnel/VPN deployment plans, peer-config checks and throughput budgets.', 'link_status': 'archived', 'license_verified': True, 'license_detail': 'GPL-3.0 (read from LICENSE)'}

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


def is_matsuridayo_nekoray_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def matsuridayo_nekoray_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def matsuridayo_nekoray_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def matsuridayo_nekoray_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def matsuridayo_nekoray_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_matsuridayo_nekoray_available",
    "matsuridayo_nekoray_get_info",
    "matsuridayo_nekoray_memory_add",
    "matsuridayo_nekoray_memory_search",
    "matsuridayo_nekoray_run",
]
