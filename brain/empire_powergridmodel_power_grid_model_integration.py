"""Power Grid Model integration for OKTIMAS (2501/550) — power-grid.

Upstream : https://github.com/powergridmodel/power-grid-model
License  : MPL-2.0
Tier     : native-offline
Ops      : demo | grid_plan | powerflow_check | grid_budget

What OKTIMAS does with it: High-performance power-system calculations.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2501, 'slug': 'powergridmodel/power-grid-model', 'name': 'Power Grid Model', 'license': 'MPL-2.0', 'domain': 'power-grid', 'summary': 'High-performance power-system calculations.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Mozilla Public License 2.0'}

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


def is_powergridmodel_power_grid_model_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def powergridmodel_power_grid_model_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def powergridmodel_power_grid_model_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def powergridmodel_power_grid_model_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def powergridmodel_power_grid_model_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_powergridmodel_power_grid_model_available",
    "powergridmodel_power_grid_model_get_info",
    "powergridmodel_power_grid_model_memory_add",
    "powergridmodel_power_grid_model_memory_search",
    "powergridmodel_power_grid_model_run",
]
