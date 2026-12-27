"""AIOS integration for OKTIMAS (277/550) — agent-architecture.

Upstream : https://github.com/agiresearch/AIOS
License  : unverified
Tier     : native-offline
Ops      : demo | pipeline | team_select | plan | score | vote | reflect | compress

What OKTIMAS does with it: agent OS with scheduling; OKTIMAS gets resource-scheduling ops.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 277, 'slug': 'agiresearch/AIOS', 'name': 'AIOS', 'license': 'unverified', 'domain': 'agent-architecture', 'summary': 'agent OS with scheduling; OKTIMAS gets resource-scheduling ops.', 'extra_ops': ['pipeline', 'team_select', 'plan'], 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_agiresearch_aios_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def agiresearch_aios_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def agiresearch_aios_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def agiresearch_aios_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def agiresearch_aios_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_agiresearch_aios_available",
    "agiresearch_aios_get_info",
    "agiresearch_aios_memory_add",
    "agiresearch_aios_memory_search",
    "agiresearch_aios_run",
]
