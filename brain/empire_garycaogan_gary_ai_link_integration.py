"""Gary AI Link integration for OKTIMAS (6158/550) — agent-society.

Upstream : https://github.com/garycaogan/gary-ai-link
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | vote | episode_stats

What OKTIMAS does with it: AI link（原名借脑）：把团队里 AI 用得最好的那个人的 AI，借给每个人。Let coding agents on different machines start, continue and read each other's sessions (Claude Code ↔ Codex), with per-person permissions and rules. No inbound ports.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6158, 'slug': 'garycaogan/gary-ai-link', 'name': 'Gary AI Link', 'license': 'MIT', 'domain': 'agent-society', 'summary': "AI link（原名借脑）：把团队里 AI 用得最好的那个人的 AI，借给每个人。Let coding agents on different machines start, continue and read each other's sessions (Claude Code ↔ Codex), with per-person permissions and rules. No inbound ports.", 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_garycaogan_gary_ai_link_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def garycaogan_gary_ai_link_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def garycaogan_gary_ai_link_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def garycaogan_gary_ai_link_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def garycaogan_gary_ai_link_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_garycaogan_gary_ai_link_available",
    "garycaogan_gary_ai_link_get_info",
    "garycaogan_gary_ai_link_memory_add",
    "garycaogan_gary_ai_link_memory_search",
    "garycaogan_gary_ai_link_run",
]
