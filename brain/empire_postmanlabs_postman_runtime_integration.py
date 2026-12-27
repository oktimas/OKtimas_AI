"""postman-runtime integration for OKTIMAS (6851/550) — test-automation.

Upstream : https://github.com/postmanlabs/postman-runtime
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | test_plan | property_plan | mutation_plan | fixture_plan

What OKTIMAS does with it: postman-runtime (postmanlabs) — test plan, collection check and run budget.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6851, 'slug': 'postmanlabs/postman-runtime', 'name': 'postman-runtime', 'license': 'Apache-2.0', 'domain': 'test-automation', 'summary': 'postman-runtime (postmanlabs) — test plan, collection check and run budget.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE.md)'}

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


def is_postmanlabs_postman_runtime_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def postmanlabs_postman_runtime_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def postmanlabs_postman_runtime_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def postmanlabs_postman_runtime_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def postmanlabs_postman_runtime_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_postmanlabs_postman_runtime_available",
    "postmanlabs_postman_runtime_get_info",
    "postmanlabs_postman_runtime_memory_add",
    "postmanlabs_postman_runtime_memory_search",
    "postmanlabs_postman_runtime_run",
]
