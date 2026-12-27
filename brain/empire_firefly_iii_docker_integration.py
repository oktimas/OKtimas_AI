"""Firefly Docker integration for OKTIMAS (7467/550) — self-hosting.

Upstream : https://github.com/firefly-iii/docker
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | deploy_plan | service_catalog | rollback_plan

What OKTIMAS does with it: Firefly Docker (firefly-iii) — deployment plan, service catalogue and rollback policy.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7467, 'slug': 'firefly-iii/docker', 'name': 'Firefly Docker', 'license': 'AGPL-3.0', 'domain': 'self-hosting', 'summary': 'Firefly Docker (firefly-iii) — deployment plan, service catalogue and rollback policy.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'AGPL-3.0 (read from license)'}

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


def is_firefly_iii_docker_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def firefly_iii_docker_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def firefly_iii_docker_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def firefly_iii_docker_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def firefly_iii_docker_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_firefly_iii_docker_available",
    "firefly_iii_docker_get_info",
    "firefly_iii_docker_memory_add",
    "firefly_iii_docker_memory_search",
    "firefly_iii_docker_run",
]
