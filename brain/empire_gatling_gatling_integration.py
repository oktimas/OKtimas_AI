"""Gatling integration for OKTIMAS (1002/550) — load-testing.

Upstream : https://github.com/gatling/gatling
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | scenario_plan | load_plan | slo_load_check

What OKTIMAS does with it: Scala/Java load-testing framework with a scenario DSL.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1002, 'slug': 'gatling/gatling', 'name': 'Gatling', 'license': 'Apache-2.0', 'domain': 'load-testing', 'summary': 'Scala/Java load-testing framework with a scenario DSL.', 'extra_ops': ['scenario_plan', 'load_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE.txt)'}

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


def is_gatling_gatling_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def gatling_gatling_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def gatling_gatling_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def gatling_gatling_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def gatling_gatling_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_gatling_gatling_available",
    "gatling_gatling_get_info",
    "gatling_gatling_memory_add",
    "gatling_gatling_memory_search",
    "gatling_gatling_run",
]
