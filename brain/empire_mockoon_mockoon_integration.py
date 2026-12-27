"""Mockoon integration for OKTIMAS (979/550) — api-contract.

Upstream : https://github.com/mockoon/mockoon
License  : MIT
Tier     : native-offline
Ops      : demo | mock_plan | contract_plan | api_test_plan | compat_check

What OKTIMAS does with it: Desktop API mocking with a GUI and templated responses.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 979, 'slug': 'mockoon/mockoon', 'name': 'Mockoon', 'license': 'MIT', 'domain': 'api-contract', 'summary': 'Desktop API mocking with a GUI and templated responses.', 'extra_ops': ['mock_plan'], 'link_status': 'unchecked', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE.md)'}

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


def is_mockoon_mockoon_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def mockoon_mockoon_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def mockoon_mockoon_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def mockoon_mockoon_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def mockoon_mockoon_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_mockoon_mockoon_available",
    "mockoon_mockoon_get_info",
    "mockoon_mockoon_memory_add",
    "mockoon_mockoon_memory_search",
    "mockoon_mockoon_run",
]
