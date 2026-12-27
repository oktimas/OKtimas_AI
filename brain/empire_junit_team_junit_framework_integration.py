"""junit-framework integration for OKTIMAS (8486/550) — jvm-ecosystem.

Upstream : https://github.com/junit-team/junit-framework
License  : EPL-2.0
Tier     : native-offline
Ops      : demo | jvm_plan | jvm_config_check | jvm_heap_budget | jvm_feature_matrix

What OKTIMAS does with it: junit-framework (junit-team) — JVM plan, dependency/BOM check and heap/GC budget.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8486, 'slug': 'junit-team/junit-framework', 'name': 'junit-framework', 'license': 'EPL-2.0', 'domain': 'jvm-ecosystem', 'summary': 'junit-framework (junit-team) — JVM plan, dependency/BOM check and heap/GC budget.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'EPL-2.0 (read from LICENSE.md)'}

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


def is_junit_team_junit_framework_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def junit_team_junit_framework_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def junit_team_junit_framework_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def junit_team_junit_framework_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def junit_team_junit_framework_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_junit_team_junit_framework_available",
    "junit_team_junit_framework_get_info",
    "junit_team_junit_framework_memory_add",
    "junit_team_junit_framework_memory_search",
    "junit_team_junit_framework_run",
]
