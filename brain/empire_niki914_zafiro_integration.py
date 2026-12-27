"""Zafiro integration for OKTIMAS (3690/550) — prompt-optimization.

Upstream : https://github.com/niki914/zafiro
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: BYOK AI Agent on Android - Phone/Browser-Use · JIT Xposed Patching · Shell · SSH · Python · Web Search. Supports Skills & MCP, built with M3E, runs via Shizuku.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3690, 'slug': 'niki914/zafiro', 'name': 'Zafiro', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': 'BYOK AI Agent on Android - Phone/Browser-Use · JIT Xposed Patching · Shell · SSH · Python · Web Search. Supports Skills & MCP, built with M3E, runs via Shizuku.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_niki914_zafiro_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def niki914_zafiro_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def niki914_zafiro_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def niki914_zafiro_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def niki914_zafiro_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_niki914_zafiro_available",
    "niki914_zafiro_get_info",
    "niki914_zafiro_memory_add",
    "niki914_zafiro_memory_search",
    "niki914_zafiro_run",
]
