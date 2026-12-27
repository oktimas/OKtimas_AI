"""Multi-Agents-Debate integration for OKTIMAS (31/550) — agent-architecture.

Upstream : https://github.com/Skytliang/Multi-Agents-Debate
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | debate | vote | plan | score | reflect | compress

What OKTIMAS does with it: multi-agent debate with diverse personas; OKTIMAS gets stance diversity scoring.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 31, 'slug': 'Skytliang/Multi-Agents-Debate', 'name': 'Multi-Agents-Debate', 'license': 'GPL-3.0', 'domain': 'agent-architecture', 'summary': 'multi-agent debate with diverse personas; OKTIMAS gets stance diversity scoring.', 'extra_ops': ['debate', 'vote'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GPL-3.0 (read from LICENSE)'}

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


def is_skytliang_multi_agents_debate_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def skytliang_multi_agents_debate_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def skytliang_multi_agents_debate_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def skytliang_multi_agents_debate_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def skytliang_multi_agents_debate_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_skytliang_multi_agents_debate_available",
    "skytliang_multi_agents_debate_get_info",
    "skytliang_multi_agents_debate_memory_add",
    "skytliang_multi_agents_debate_memory_search",
    "skytliang_multi_agents_debate_run",
]
