"""Vero integration for OKTIMAS (4692/550) — benchmark.

Upstream : https://github.com/sunblaze-ucb/vero
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | grade | report | needle | normalize

What OKTIMAS does with it: Vero is a repository-level benchmark for evaluating AI agents’ ability to build formally verified software in Lean 4.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4692, 'slug': 'sunblaze-ucb/vero', 'name': 'Vero', 'license': 'Apache-2.0', 'domain': 'benchmark', 'summary': 'Vero is a repository-level benchmark for evaluating AI agents’ ability to build formally verified software in Lean 4.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_sunblaze_ucb_vero_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def sunblaze_ucb_vero_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def sunblaze_ucb_vero_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def sunblaze_ucb_vero_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def sunblaze_ucb_vero_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_sunblaze_ucb_vero_available",
    "sunblaze_ucb_vero_get_info",
    "sunblaze_ucb_vero_memory_add",
    "sunblaze_ucb_vero_memory_search",
    "sunblaze_ucb_vero_run",
]
