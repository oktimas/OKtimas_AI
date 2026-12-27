"""Ghostwriter integration for OKTIMAS (10243/550) — prompt-optimization.

Upstream : https://github.com/superzhang21/ghostwriter
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: 影子作家 · 为角色建立可复用的写作与语言特征模型，让 AI 稳定地「像某个人」说话。Python / Agent Skill 双形态。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 10243, 'slug': 'superzhang21/ghostwriter', 'name': 'Ghostwriter', 'license': 'NOASSERTION', 'domain': 'prompt-optimization', 'summary': '影子作家 · 为角色建立可复用的写作与语言特征模型，让 AI 稳定地「像某个人」说话。Python / Agent Skill 双形态。.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_superzhang21_ghostwriter_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def superzhang21_ghostwriter_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def superzhang21_ghostwriter_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def superzhang21_ghostwriter_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def superzhang21_ghostwriter_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_superzhang21_ghostwriter_available",
    "superzhang21_ghostwriter_get_info",
    "superzhang21_ghostwriter_memory_add",
    "superzhang21_ghostwriter_memory_search",
    "superzhang21_ghostwriter_run",
]
