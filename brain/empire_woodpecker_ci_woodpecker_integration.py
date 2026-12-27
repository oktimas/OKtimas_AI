"""Woodpecker CI integration for OKTIMAS (955/550) — self-hosting.

Upstream : https://github.com/woodpecker-ci/woodpecker
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | deploy_plan | service_catalog | rollback_plan

What OKTIMAS does with it: Simple self-hosted CI/CD pipeline engine.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 955, 'slug': 'woodpecker-ci/woodpecker', 'name': 'Woodpecker CI', 'license': 'Apache-2.0', 'domain': 'self-hosting', 'summary': 'Simple self-hosted CI/CD pipeline engine.', 'extra_ops': ['deploy_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_woodpecker_ci_woodpecker_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def woodpecker_ci_woodpecker_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def woodpecker_ci_woodpecker_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def woodpecker_ci_woodpecker_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def woodpecker_ci_woodpecker_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_woodpecker_ci_woodpecker_available",
    "woodpecker_ci_woodpecker_get_info",
    "woodpecker_ci_woodpecker_memory_add",
    "woodpecker_ci_woodpecker_memory_search",
    "woodpecker_ci_woodpecker_run",
]
