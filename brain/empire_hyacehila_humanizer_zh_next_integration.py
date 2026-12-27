"""Humanizer Zh Next integration for OKTIMAS (9746/550) — prompt-optimization.

Upstream : https://github.com/Hyacehila/humanizer-zh-next
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: 去除中文文本中 AI 写作痕迹的 Agent Skill（基于 blader/humanizer 与 op7418/humanizer-zh）.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9746, 'slug': 'Hyacehila/humanizer-zh-next', 'name': 'Humanizer Zh Next', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': '去除中文文本中 AI 写作痕迹的 Agent Skill（基于 blader/humanizer 与 op7418/humanizer-zh）.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_hyacehila_humanizer_zh_next_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def hyacehila_humanizer_zh_next_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def hyacehila_humanizer_zh_next_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def hyacehila_humanizer_zh_next_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def hyacehila_humanizer_zh_next_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_hyacehila_humanizer_zh_next_available",
    "hyacehila_humanizer_zh_next_get_info",
    "hyacehila_humanizer_zh_next_memory_add",
    "hyacehila_humanizer_zh_next_memory_search",
    "hyacehila_humanizer_zh_next_run",
]
