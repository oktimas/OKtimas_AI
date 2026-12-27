"""anthropic cookbook integration for OKTIMAS (53) — prompt-optimization.

Upstream : https://github.com/anthropics/anthropic-cookbook
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: Official Anthropic cookbook of Claude API patterns and tool use.

House implementation only.  The op algorithms are written from the upstream
README / paper / public API contract in the shared impl modules; no upstream
source is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'anthropics/anthropic-cookbook', 'name': 'anthropic cookbook', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': 'Official Anthropic cookbook of Claude API patterns and tool use.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)', 'link_status': 'ok', 'user_num': 53, 'list_id': '547', 'source': 'user list 547 (2026-12-06)', 'num': 1781, 'license_source': 'file', 'display_num': 53, 'url': 'https://github.com/anthropics/anthropic-cookbook'}

SLUG = SPEC["slug"]
SLUG_ID = _er.slug_of(SPEC)
INFO = {
    "name": SPEC["name"],
    "slug": SLUG,
    "url": SPEC.get("url", ""),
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
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_anthropics_anthropic_cookbook_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def anthropics_anthropic_cookbook_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def anthropics_anthropic_cookbook_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def anthropics_anthropic_cookbook_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def anthropics_anthropic_cookbook_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_anthropics_anthropic_cookbook_available",
    "anthropics_anthropic_cookbook_get_info",
    "anthropics_anthropic_cookbook_memory_add",
    "anthropics_anthropic_cookbook_memory_search",
    "anthropics_anthropic_cookbook_run",
]
