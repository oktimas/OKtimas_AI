"""Bibigpt Skill integration for OKTIMAS (6810/550) — prompt-optimization.

Upstream : https://github.com/JimmyLv/bibigpt-skill
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: Video summarizer MCP server + agent skills for Claude Code, Cursor, Codex & ChatGPT — summarize YouTube, Bilibili (B站) and podcasts (小宇宙) with timestamps.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6810, 'slug': 'JimmyLv/bibigpt-skill', 'name': 'Bibigpt Skill', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': 'Video summarizer MCP server + agent skills for Claude Code, Cursor, Codex & ChatGPT — summarize YouTube, Bilibili (B站) and podcasts (小宇宙) with timestamps.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_jimmylv_bibigpt_skill_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def jimmylv_bibigpt_skill_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def jimmylv_bibigpt_skill_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def jimmylv_bibigpt_skill_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def jimmylv_bibigpt_skill_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_jimmylv_bibigpt_skill_available",
    "jimmylv_bibigpt_skill_get_info",
    "jimmylv_bibigpt_skill_memory_add",
    "jimmylv_bibigpt_skill_memory_search",
    "jimmylv_bibigpt_skill_run",
]
