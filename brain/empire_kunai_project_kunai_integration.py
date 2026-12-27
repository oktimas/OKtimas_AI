"""kunai-project/kunai integration for OKTIMAS (9176/550) — edr-telemetry.

Upstream : https://github.com/kunai-project/kunai
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | edr_policy_plan | edr_telemetry_check | edr_fleet_budget

What OKTIMAS does with it: kunai (kunai-project) — endpoint telemetry plans, agent-health checks and fleet budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9176, 'slug': 'kunai-project/kunai', 'name': 'kunai-project/kunai', 'license': 'GPL-3.0', 'domain': 'edr-telemetry', 'summary': 'kunai (kunai-project) — endpoint telemetry plans, agent-health checks and fleet budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GPL-3.0 (read from LICENSE)'}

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


def is_kunai_project_kunai_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def kunai_project_kunai_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def kunai_project_kunai_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def kunai_project_kunai_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def kunai_project_kunai_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_kunai_project_kunai_available",
    "kunai_project_kunai_get_info",
    "kunai_project_kunai_memory_add",
    "kunai_project_kunai_memory_search",
    "kunai_project_kunai_run",
]
