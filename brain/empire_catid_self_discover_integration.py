"""self-discover integration for OKTIMAS (21/550) — agent-architecture.

Upstream : https://github.com/catid/self-discover
License  : BSD-3-Clause
Tier     : native-offline
Ops      : demo | discover_structure | discover | plan | score | vote | reflect | compress

What OKTIMAS does with it: LLM composes its own reasoning structure from atomic modules; OKTIMAS gets structure composition.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 21, 'slug': 'catid/self-discover', 'name': 'self-discover', 'license': 'BSD-3-Clause', 'domain': 'agent-architecture', 'summary': 'LLM composes its own reasoning structure from atomic modules; OKTIMAS gets structure composition.', 'extra_ops': ['discover_structure', 'discover'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'BSD-3-Clause (read from LICENSE)'}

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


def is_catid_self_discover_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def catid_self_discover_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def catid_self_discover_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def catid_self_discover_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def catid_self_discover_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_catid_self_discover_available",
    "catid_self_discover_get_info",
    "catid_self_discover_memory_add",
    "catid_self_discover_memory_search",
    "catid_self_discover_run",
]
