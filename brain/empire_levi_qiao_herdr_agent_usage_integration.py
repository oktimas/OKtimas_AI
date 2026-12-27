"""Herdr Agent Usage integration for OKTIMAS (6432/550) — agent-architecture.

Upstream : https://github.com/levi-qiao/herdr-agent-usage
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: Credential-scoped AI usage, context, and cache in Herdr for Claude, Codex, Grok, Agy, OpenCode, Pi, omp, Devin, Muse, MiMo, Kilo, Antigravity, and Cursor.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6432, 'slug': 'levi-qiao/herdr-agent-usage', 'name': 'Herdr Agent Usage', 'license': 'MIT', 'domain': 'agent-architecture', 'summary': 'Credential-scoped AI usage, context, and cache in Herdr for Claude, Codex, Grok, Agy, OpenCode, Pi, omp, Devin, Muse, MiMo, Kilo, Antigravity, and Cursor.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_levi_qiao_herdr_agent_usage_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def levi_qiao_herdr_agent_usage_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def levi_qiao_herdr_agent_usage_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def levi_qiao_herdr_agent_usage_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def levi_qiao_herdr_agent_usage_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_levi_qiao_herdr_agent_usage_available",
    "levi_qiao_herdr_agent_usage_get_info",
    "levi_qiao_herdr_agent_usage_memory_add",
    "levi_qiao_herdr_agent_usage_memory_search",
    "levi_qiao_herdr_agent_usage_run",
]
