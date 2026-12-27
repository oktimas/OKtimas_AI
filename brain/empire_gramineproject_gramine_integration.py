"""Gramine integration for OKTIMAS (1897/550) — runtime-security.

Upstream : https://github.com/gramineproject/gramine
License  : LGPL-3.0
Tier     : native-offline
Ops      : demo | rule_eval | log_parse | waf_plan

What OKTIMAS does with it: Library OS that runs unmodified apps in a trusted execution environment.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1897, 'slug': 'gramineproject/gramine', 'name': 'Gramine', 'license': 'LGPL-3.0', 'domain': 'runtime-security', 'summary': 'Library OS that runs unmodified apps in a trusted execution environment.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'LGPL-3.0 (read from LICENSE.txt)'}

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


def is_gramineproject_gramine_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def gramineproject_gramine_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def gramineproject_gramine_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def gramineproject_gramine_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def gramineproject_gramine_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_gramineproject_gramine_available",
    "gramineproject_gramine_get_info",
    "gramineproject_gramine_memory_add",
    "gramineproject_gramine_memory_search",
    "gramineproject_gramine_run",
]
