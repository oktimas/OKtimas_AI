"""Awesome Vibe Coding Websites integration for OKTIMAS (12330/550) — prompt-optimization.

Upstream : https://github.com/liyupi/awesome-vibe-coding-websites
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: Vibe coding website templates: 820+ original websites and 1750+ live demos built by 17 AI models (Claude, GPT, MiniMax, GLM, Gemini, Kimi, Grok, DeepSeek). Each has the exact prompt and DESIGN.md — paste into Claude Code, Cursor or Codex…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 12330, 'slug': 'liyupi/awesome-vibe-coding-websites', 'name': 'Awesome Vibe Coding Websites', 'license': 'NOASSERTION', 'domain': 'prompt-optimization', 'summary': 'Vibe coding website templates: 820+ original websites and 1750+ live demos built by 17 AI models (Claude, GPT, MiniMax, GLM, Gemini, Kimi, Grok, DeepSeek). Each has the exact prompt and DESIGN.md — paste into Claude Code, Cursor or Codex…', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_liyupi_awesome_vibe_coding_websites_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def liyupi_awesome_vibe_coding_websites_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def liyupi_awesome_vibe_coding_websites_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def liyupi_awesome_vibe_coding_websites_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def liyupi_awesome_vibe_coding_websites_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_liyupi_awesome_vibe_coding_websites_available",
    "liyupi_awesome_vibe_coding_websites_get_info",
    "liyupi_awesome_vibe_coding_websites_memory_add",
    "liyupi_awesome_vibe_coding_websites_memory_search",
    "liyupi_awesome_vibe_coding_websites_run",
]
