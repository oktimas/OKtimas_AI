"""Source First integration for OKTIMAS (6953/550) — prompt-optimization.

Upstream : https://github.com/XXiaer/source-first
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: 避免重复造轮子，先有出处 (source-first)：动手之前先找依据的 AI Agent Skill（文献检索与项目查重）.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6953, 'slug': 'XXiaer/source-first', 'name': 'Source First', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': '避免重复造轮子，先有出处 (source-first)：动手之前先找依据的 AI Agent Skill（文献检索与项目查重）.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_xxiaer_source_first_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def xxiaer_source_first_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def xxiaer_source_first_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def xxiaer_source_first_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def xxiaer_source_first_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_xxiaer_source_first_available",
    "xxiaer_source_first_get_info",
    "xxiaer_source_first_memory_add",
    "xxiaer_source_first_memory_search",
    "xxiaer_source_first_run",
]
