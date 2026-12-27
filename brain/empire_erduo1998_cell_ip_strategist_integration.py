"""Ip Strategist integration for OKTIMAS (5761/550) — prompt-optimization.

Upstream : https://github.com/erduo1998-cell/ip-strategist
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: 让任何 AI agent 变身个人 IP 打造策略师的开源 skill · 耳总个人实战经验沉淀 · 诊契行盘闭环 · 不碰剪辑.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5761, 'slug': 'erduo1998-cell/ip-strategist', 'name': 'Ip Strategist', 'license': 'NOASSERTION', 'domain': 'prompt-optimization', 'summary': '让任何 AI agent 变身个人 IP 打造策略师的开源 skill · 耳总个人实战经验沉淀 · 诊契行盘闭环 · 不碰剪辑.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_erduo1998_cell_ip_strategist_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def erduo1998_cell_ip_strategist_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def erduo1998_cell_ip_strategist_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def erduo1998_cell_ip_strategist_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def erduo1998_cell_ip_strategist_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_erduo1998_cell_ip_strategist_available",
    "erduo1998_cell_ip_strategist_get_info",
    "erduo1998_cell_ip_strategist_memory_add",
    "erduo1998_cell_ip_strategist_memory_search",
    "erduo1998_cell_ip_strategist_run",
]
