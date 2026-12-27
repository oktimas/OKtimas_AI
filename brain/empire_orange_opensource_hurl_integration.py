"""Hurl integration for OKTIMAS (986/550) — api-contract.

Upstream : https://github.com/Orange-OpenSource/hurl
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | api_test_plan | contract_plan | mock_plan | compat_check

What OKTIMAS does with it: Run HTTP requests written in plain text with assertions (Hurl).

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 986, 'slug': 'Orange-OpenSource/hurl', 'name': 'Hurl', 'license': 'Apache-2.0', 'domain': 'api-contract', 'summary': 'Run HTTP requests written in plain text with assertions (Hurl).', 'extra_ops': ['api_test_plan'], 'link_status': 'unchecked', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_orange_opensource_hurl_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def orange_opensource_hurl_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def orange_opensource_hurl_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def orange_opensource_hurl_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def orange_opensource_hurl_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_orange_opensource_hurl_available",
    "orange_opensource_hurl_get_info",
    "orange_opensource_hurl_memory_add",
    "orange_opensource_hurl_memory_search",
    "orange_opensource_hurl_run",
]
