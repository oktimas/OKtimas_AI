"""TorchCP integration for OKTIMAS (816/550) — uncertainty-calibration.

Upstream : https://github.com/ml-stat-Sustech/TorchCP
License  : LGPL-3.0
Tier     : native-offline
Ops      : demo | coverage_check | conformal_interval | calibration_curve | risk_coverage

What OKTIMAS does with it: Conformal prediction library for PyTorch models.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 816, 'slug': 'ml-stat-Sustech/TorchCP', 'name': 'TorchCP', 'license': 'LGPL-3.0', 'domain': 'uncertainty-calibration', 'summary': 'Conformal prediction library for PyTorch models.', 'extra_ops': ['coverage_check'], 'link_status': 'unchecked', 'license_verified': True, 'license_detail': 'LGPL-3.0 (read from LICENSE)'}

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


def is_ml_stat_sustech_torchcp_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def ml_stat_sustech_torchcp_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def ml_stat_sustech_torchcp_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def ml_stat_sustech_torchcp_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def ml_stat_sustech_torchcp_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_ml_stat_sustech_torchcp_available",
    "ml_stat_sustech_torchcp_get_info",
    "ml_stat_sustech_torchcp_memory_add",
    "ml_stat_sustech_torchcp_memory_search",
    "ml_stat_sustech_torchcp_run",
]
