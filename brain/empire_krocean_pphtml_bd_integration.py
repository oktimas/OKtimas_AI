"""PPHTML BD integration for OKTIMAS (6402/550) — prompt-optimization.

Upstream : https://github.com/Krocean/PPHTML-BD
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: HTML-in-PPT AI agent skill: live web pages inside PowerPoint slide shows · PPT 슬라이드 쇼 안에서 웹 페이지가 그대로 움직이는 AI 스킬 (Claude Code · Codex · Gemini CLI).

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6402, 'slug': 'Krocean/PPHTML-BD', 'name': 'PPHTML BD', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': 'HTML-in-PPT AI agent skill: live web pages inside PowerPoint slide shows · PPT 슬라이드 쇼 안에서 웹 페이지가 그대로 움직이는 AI 스킬 (Claude Code · Codex · Gemini CLI).', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_krocean_pphtml_bd_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def krocean_pphtml_bd_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def krocean_pphtml_bd_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def krocean_pphtml_bd_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def krocean_pphtml_bd_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_krocean_pphtml_bd_available",
    "krocean_pphtml_bd_get_info",
    "krocean_pphtml_bd_memory_add",
    "krocean_pphtml_bd_memory_search",
    "krocean_pphtml_bd_run",
]
