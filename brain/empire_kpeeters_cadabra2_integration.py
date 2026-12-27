"""cadabra2 integration for OKTIMAS (4968/550) — astro-science.

Upstream : https://github.com/kpeeters/cadabra2
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | science_pipeline_plan | science_config_check | science_compute_budget

What OKTIMAS does with it: Cadabra2 (kpeeters) — scientific pipeline plans, run-config checks and compute budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4968, 'slug': 'kpeeters/cadabra2', 'name': 'cadabra2', 'license': 'GPL-3.0', 'domain': 'astro-science', 'summary': 'Cadabra2 (kpeeters) — scientific pipeline plans, run-config checks and compute budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GPL-3.0 (read from LICENSE)'}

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


def is_kpeeters_cadabra2_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def kpeeters_cadabra2_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def kpeeters_cadabra2_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def kpeeters_cadabra2_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def kpeeters_cadabra2_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_kpeeters_cadabra2_available",
    "kpeeters_cadabra2_get_info",
    "kpeeters_cadabra2_memory_add",
    "kpeeters_cadabra2_memory_search",
    "kpeeters_cadabra2_run",
]
