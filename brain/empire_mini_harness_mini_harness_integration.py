"""Mini Harness integration for OKTIMAS (5947/550) — agent-architecture.

Upstream : https://github.com/mini-harness/mini-harness
License  : unverified
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: A small, complete Python agent harness: tools, compaction, retries, and a single-file TUI. Built to learn and use as a baseline.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5947, 'slug': 'mini-harness/mini-harness', 'name': 'Mini Harness', 'license': 'unverified', 'domain': 'agent-architecture', 'summary': 'A small, complete Python agent harness: tools, compaction, retries, and a single-file TUI. Built to learn and use as a baseline.', 'link_status': 'ok', 'license_verified': False, 'license_detail': ''}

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


def is_mini_harness_mini_harness_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def mini_harness_mini_harness_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def mini_harness_mini_harness_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def mini_harness_mini_harness_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def mini_harness_mini_harness_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_mini_harness_mini_harness_available",
    "mini_harness_mini_harness_get_info",
    "mini_harness_mini_harness_memory_add",
    "mini_harness_mini_harness_memory_search",
    "mini_harness_mini_harness_run",
]
