"""micronaut-core integration for OKTIMAS (4583/550) — web-framework-jvm.

Upstream : https://github.com/micronaut-projects/micronaut-core
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | jvmweb_plan | filter_check | jvmweb_budget

What OKTIMAS does with it: micronaut-core (micronaut-projects) — service plans, route/filter checks and thread-pool budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4583, 'slug': 'micronaut-projects/micronaut-core', 'name': 'micronaut-core', 'license': 'Apache-2.0', 'domain': 'web-framework-jvm', 'summary': 'micronaut-core (micronaut-projects) — service plans, route/filter checks and thread-pool budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_micronaut_projects_micronaut_core_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def micronaut_projects_micronaut_core_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def micronaut_projects_micronaut_core_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def micronaut_projects_micronaut_core_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def micronaut_projects_micronaut_core_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_micronaut_projects_micronaut_core_available",
    "micronaut_projects_micronaut_core_get_info",
    "micronaut_projects_micronaut_core_memory_add",
    "micronaut_projects_micronaut_core_memory_search",
    "micronaut_projects_micronaut_core_run",
]
