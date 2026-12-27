"""Rtl For Vs Code Agents integration for OKTIMAS (4763/550) — agent-architecture.

Upstream : https://github.com/GuyRonnen/rtl-for-vs-code-agents
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: Native-like RTL support for VS Code AI Agents (i.e. GitHub Copilot) with proper LTR code block formatting. Optimized for Hebrew, Arabic, and Persian.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4763, 'slug': 'GuyRonnen/rtl-for-vs-code-agents', 'name': 'Rtl For Vs Code Agents', 'license': 'GPL-3.0', 'domain': 'agent-architecture', 'summary': 'Native-like RTL support for VS Code AI Agents (i.e. GitHub Copilot) with proper LTR code block formatting. Optimized for Hebrew, Arabic, and Persian.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GNU General Public License v3.0'}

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


def is_guyronnen_rtl_for_vs_code_agents_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def guyronnen_rtl_for_vs_code_agents_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def guyronnen_rtl_for_vs_code_agents_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def guyronnen_rtl_for_vs_code_agents_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def guyronnen_rtl_for_vs_code_agents_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_guyronnen_rtl_for_vs_code_agents_available",
    "guyronnen_rtl_for_vs_code_agents_get_info",
    "guyronnen_rtl_for_vs_code_agents_memory_add",
    "guyronnen_rtl_for_vs_code_agents_memory_search",
    "guyronnen_rtl_for_vs_code_agents_run",
]
