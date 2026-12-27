"""AI Sales Team Claude integration for OKTIMAS (3160/550) — prompt-optimization.

Upstream : https://github.com/zubair-trabzada/ai-sales-team-claude
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: AI-powered sales team for Claude Code. Research prospects, qualify leads (BANT + MEDDIC), find decision makers, generate outreach sequences, prepare for meetings, write proposals, and produce PDF pipeline reports — 14 skills, 5 parallel…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3160, 'slug': 'zubair-trabzada/ai-sales-team-claude', 'name': 'AI Sales Team Claude', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': 'AI-powered sales team for Claude Code. Research prospects, qualify leads (BANT + MEDDIC), find decision makers, generate outreach sequences, prepare for meetings, write proposals, and produce PDF pipeline reports — 14 skills, 5 parallel…', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_zubair_trabzada_ai_sales_team_claude_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def zubair_trabzada_ai_sales_team_claude_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def zubair_trabzada_ai_sales_team_claude_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def zubair_trabzada_ai_sales_team_claude_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def zubair_trabzada_ai_sales_team_claude_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_zubair_trabzada_ai_sales_team_claude_available",
    "zubair_trabzada_ai_sales_team_claude_get_info",
    "zubair_trabzada_ai_sales_team_claude_memory_add",
    "zubair_trabzada_ai_sales_team_claude_memory_search",
    "zubair_trabzada_ai_sales_team_claude_run",
]
