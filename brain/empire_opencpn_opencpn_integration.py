"""OpenCPN integration for OKTIMAS (1697/550) — navigation-sim.

Upstream : https://github.com/OpenCPN/OpenCPN
License  : unverified
Tier     : native-offline
Ops      : demo | route_budget | track_plan | flight_sim_plan

What OKTIMAS does with it: Marine chart plotter with AIS and routing support.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1697, 'slug': 'OpenCPN/OpenCPN', 'name': 'OpenCPN', 'license': 'unverified', 'domain': 'navigation-sim', 'summary': 'Marine chart plotter with AIS and routing support.', 'extra_ops': ['route_budget', 'track_plan'], 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_opencpn_opencpn_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def opencpn_opencpn_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def opencpn_opencpn_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def opencpn_opencpn_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def opencpn_opencpn_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_opencpn_opencpn_available",
    "opencpn_opencpn_get_info",
    "opencpn_opencpn_memory_add",
    "opencpn_opencpn_memory_search",
    "opencpn_opencpn_run",
]
