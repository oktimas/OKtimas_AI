"""Spotter integration for OKTIMAS (5826/550) — benchmark.

Upstream : https://github.com/zqc3117/Spotter
License  : MIT
Tier     : native-offline
Ops      : demo | grade | report | needle | normalize

What OKTIMAS does with it: Official codebase for Spotter: Let the Embodied Model Lead, and the VLM Reflect for It.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5826, 'slug': 'zqc3117/Spotter', 'name': 'Spotter', 'license': 'MIT', 'domain': 'benchmark', 'summary': 'Official codebase for Spotter: Let the Embodied Model Lead, and the VLM Reflect for It.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_zqc3117_spotter_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def zqc3117_spotter_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def zqc3117_spotter_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def zqc3117_spotter_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def zqc3117_spotter_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_zqc3117_spotter_available",
    "zqc3117_spotter_get_info",
    "zqc3117_spotter_memory_add",
    "zqc3117_spotter_memory_search",
    "zqc3117_spotter_run",
]
