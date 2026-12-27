"""htm.core integration for OKTIMAS (448/550) — neuro-symbolic.

Upstream : https://github.com/htm-community/htm.core
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | sdr | sdr_overlap | plan | score | episode_stats | compress

What OKTIMAS does with it: hierarchical temporal memory; OKTIMAS gets SDR ops.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 448, 'slug': 'htm-community/htm.core', 'name': 'htm.core', 'license': 'AGPL-3.0', 'domain': 'neuro-symbolic', 'summary': 'hierarchical temporal memory; OKTIMAS gets SDR ops.', 'extra_ops': ['sdr', 'sdr_overlap'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'AGPL-3.0 (read from LICENSE.txt)'}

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


def is_htm_community_htm_core_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def htm_community_htm_core_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def htm_community_htm_core_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def htm_community_htm_core_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def htm_community_htm_core_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_htm_community_htm_core_available",
    "htm_community_htm_core_get_info",
    "htm_community_htm_core_memory_add",
    "htm_community_htm_core_memory_search",
    "htm_community_htm_core_run",
]
