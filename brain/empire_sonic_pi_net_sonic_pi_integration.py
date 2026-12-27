"""sonic-pi integration for OKTIMAS (3666/550) — live-coding.

Upstream : https://github.com/sonic-pi-net/sonic-pi
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | live_plan | pattern_check | performance_budget

What OKTIMAS does with it: Sonic-pi (sonic-pi-net) — live-set planning, pattern syntax checks and performance budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3666, 'slug': 'sonic-pi-net/sonic-pi', 'name': 'sonic-pi', 'license': 'AGPL-3.0', 'domain': 'live-coding', 'summary': 'Sonic-pi (sonic-pi-net) — live-set planning, pattern syntax checks and performance budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'AGPL-3.0 (read from LICENSE.md)'}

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


def is_sonic_pi_net_sonic_pi_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def sonic_pi_net_sonic_pi_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def sonic_pi_net_sonic_pi_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def sonic_pi_net_sonic_pi_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def sonic_pi_net_sonic_pi_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_sonic_pi_net_sonic_pi_available",
    "sonic_pi_net_sonic_pi_get_info",
    "sonic_pi_net_sonic_pi_memory_add",
    "sonic_pi_net_sonic_pi_memory_search",
    "sonic_pi_net_sonic_pi_run",
]
