"""Vitest Testing integration for OKTIMAS (7514/550) — test-automation.

Upstream : https://github.com/vitest-dev/vitest-testing
License  : unverified
Tier     : native-offline
Ops      : demo | test_plan | property_plan | mutation_plan | fixture_plan

What OKTIMAS does with it: Vitest Testing (vitest-dev) — test plan, fixture and property/mutation budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7514, 'slug': 'vitest-dev/vitest-testing', 'name': 'Vitest Testing', 'license': 'unverified', 'domain': 'test-automation', 'summary': 'Vitest Testing (vitest-dev) — test plan, fixture and property/mutation budgets.', 'link_status': 'missing', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_vitest_dev_vitest_testing_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def vitest_dev_vitest_testing_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def vitest_dev_vitest_testing_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def vitest_dev_vitest_testing_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def vitest_dev_vitest_testing_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_vitest_dev_vitest_testing_available",
    "vitest_dev_vitest_testing_get_info",
    "vitest_dev_vitest_testing_memory_add",
    "vitest_dev_vitest_testing_memory_search",
    "vitest_dev_vitest_testing_run",
]
