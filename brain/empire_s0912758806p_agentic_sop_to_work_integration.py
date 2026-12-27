"""Agentic Sop To Work integration for OKTIMAS (5001/550) — agent-architecture.

Upstream : https://github.com/s0912758806p/agentic-sop-to-work
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: Turn human SOPs into deterministic, gated agentic workflows — a Claude Code plugin.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5001, 'slug': 's0912758806p/agentic-sop-to-work', 'name': 'Agentic Sop To Work', 'license': 'MIT', 'domain': 'agent-architecture', 'summary': 'Turn human SOPs into deterministic, gated agentic workflows — a Claude Code plugin.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_s0912758806p_agentic_sop_to_work_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def s0912758806p_agentic_sop_to_work_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def s0912758806p_agentic_sop_to_work_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def s0912758806p_agentic_sop_to_work_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def s0912758806p_agentic_sop_to_work_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_s0912758806p_agentic_sop_to_work_available",
    "s0912758806p_agentic_sop_to_work_get_info",
    "s0912758806p_agentic_sop_to_work_memory_add",
    "s0912758806p_agentic_sop_to_work_memory_search",
    "s0912758806p_agentic_sop_to_work_run",
]
