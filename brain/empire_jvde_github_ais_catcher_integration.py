"""AIS-catcher integration for OKTIMAS (1699/550) — navigation-sim.

Upstream : https://github.com/jvde-github/AIS-catcher
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | track_plan | flight_sim_plan | route_budget

What OKTIMAS does with it: Receives AIS vessel messages from an SDR or network feed.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1699, 'slug': 'jvde-github/AIS-catcher', 'name': 'AIS-catcher', 'license': 'GPL-3.0', 'domain': 'navigation-sim', 'summary': 'Receives AIS vessel messages from an SDR or network feed.', 'extra_ops': ['track_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GPL-3.0 (read from LICENSE)'}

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


def is_jvde_github_ais_catcher_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def jvde_github_ais_catcher_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def jvde_github_ais_catcher_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def jvde_github_ais_catcher_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def jvde_github_ais_catcher_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_jvde_github_ais_catcher_available",
    "jvde_github_ais_catcher_get_info",
    "jvde_github_ais_catcher_memory_add",
    "jvde_github_ais_catcher_memory_search",
    "jvde_github_ais_catcher_run",
]
