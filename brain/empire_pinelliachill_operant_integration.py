"""Operant integration for OKTIMAS (3980/550) — agent-architecture.

Upstream : https://github.com/PinelliaChill/Operant
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: Operant Beta：以多模型分工、按需通信、分层审批和经验复用为核心设计，在本机组织可追溯的 Agent 协作，并通过模块化架构扩展能力。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3980, 'slug': 'PinelliaChill/Operant', 'name': 'Operant', 'license': 'NOASSERTION', 'domain': 'agent-architecture', 'summary': 'Operant Beta：以多模型分工、按需通信、分层审批和经验复用为核心设计，在本机组织可追溯的 Agent 协作，并通过模块化架构扩展能力。.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_pinelliachill_operant_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def pinelliachill_operant_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def pinelliachill_operant_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def pinelliachill_operant_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def pinelliachill_operant_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_pinelliachill_operant_available",
    "pinelliachill_operant_get_info",
    "pinelliachill_operant_memory_add",
    "pinelliachill_operant_memory_search",
    "pinelliachill_operant_run",
]
