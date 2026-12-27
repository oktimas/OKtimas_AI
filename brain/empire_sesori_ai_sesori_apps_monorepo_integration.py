"""Sesori Apps Monorepo integration for OKTIMAS (6269/550) — agent-architecture.

Upstream : https://github.com/sesori-ai/sesori_apps_monorepo
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: One app for the AI coding agents on your computer: get notified the moment Claude Code, Codex, OpenCode, GitHub Copilot, Cursor, Antigravity, Pi, OMP, Hermes, DeepSeek or Grok Build needs you, and answer from your phone. Desktop (macOS…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6269, 'slug': 'sesori-ai/sesori_apps_monorepo', 'name': 'Sesori Apps Monorepo', 'license': 'NOASSERTION', 'domain': 'agent-architecture', 'summary': 'One app for the AI coding agents on your computer: get notified the moment Claude Code, Codex, OpenCode, GitHub Copilot, Cursor, Antigravity, Pi, OMP, Hermes, DeepSeek or Grok Build needs you, and answer from your phone. Desktop (macOS…', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_sesori_ai_sesori_apps_monorepo_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def sesori_ai_sesori_apps_monorepo_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def sesori_ai_sesori_apps_monorepo_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def sesori_ai_sesori_apps_monorepo_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def sesori_ai_sesori_apps_monorepo_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_sesori_ai_sesori_apps_monorepo_available",
    "sesori_ai_sesori_apps_monorepo_get_info",
    "sesori_ai_sesori_apps_monorepo_memory_add",
    "sesori_ai_sesori_apps_monorepo_memory_search",
    "sesori_ai_sesori_apps_monorepo_run",
]
