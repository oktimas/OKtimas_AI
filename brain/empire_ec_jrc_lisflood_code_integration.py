"""LISFLOOD integration for OKTIMAS (2332/550) — coastal-hydro.

Upstream : https://github.com/ec-jrc/lisflood-code
License  : EUPL-1.2
Tier     : native-offline
Ops      : demo | grid_plan | forcing_check | flood_scenario | sediment_budget

What OKTIMAS does with it: Flood simulation model for large river basins.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2332, 'slug': 'ec-jrc/lisflood-code', 'name': 'LISFLOOD', 'license': 'EUPL-1.2', 'domain': 'coastal-hydro', 'summary': 'Flood simulation model for large river basins.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'European Union Public License 1.2'}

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


def is_ec_jrc_lisflood_code_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def ec_jrc_lisflood_code_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def ec_jrc_lisflood_code_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def ec_jrc_lisflood_code_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def ec_jrc_lisflood_code_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_ec_jrc_lisflood_code_available",
    "ec_jrc_lisflood_code_get_info",
    "ec_jrc_lisflood_code_memory_add",
    "ec_jrc_lisflood_code_memory_search",
    "ec_jrc_lisflood_code_run",
]
