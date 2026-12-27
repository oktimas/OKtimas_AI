"""Intelligo integration for OKTIMAS (3612/550) — agent-architecture.

Upstream : https://github.com/intelligo-dev/intelligo
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: The application framework for vertical AI SaaS | auth, workspaces, billing, credits, execution boundary, page registry. You build the agent.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3612, 'slug': 'intelligo-dev/intelligo', 'name': 'Intelligo', 'license': 'Apache-2.0', 'domain': 'agent-architecture', 'summary': 'The application framework for vertical AI SaaS | auth, workspaces, billing, credits, execution boundary, page registry. You build the agent.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_intelligo_dev_intelligo_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def intelligo_dev_intelligo_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def intelligo_dev_intelligo_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def intelligo_dev_intelligo_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def intelligo_dev_intelligo_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_intelligo_dev_intelligo_available",
    "intelligo_dev_intelligo_get_info",
    "intelligo_dev_intelligo_memory_add",
    "intelligo_dev_intelligo_memory_search",
    "intelligo_dev_intelligo_run",
]
