"""Testing Library User integration for OKTIMAS (7507/550) — test-automation.

Upstream : https://github.com/testing-library/user-event
License  : MIT
Tier     : native-offline
Ops      : demo | test_plan | property_plan | mutation_plan | fixture_plan

What OKTIMAS does with it: Testing Library User (testing-library) — test plan, fixture and property/mutation budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7507, 'slug': 'testing-library/user-event', 'name': 'Testing Library User', 'license': 'MIT', 'domain': 'test-automation', 'summary': 'Testing Library User (testing-library) — test plan, fixture and property/mutation budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_testing_library_user_event_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def testing_library_user_event_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def testing_library_user_event_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def testing_library_user_event_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def testing_library_user_event_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_testing_library_user_event_available",
    "testing_library_user_event_get_info",
    "testing_library_user_event_memory_add",
    "testing_library_user_event_memory_search",
    "testing_library_user_event_run",
]
