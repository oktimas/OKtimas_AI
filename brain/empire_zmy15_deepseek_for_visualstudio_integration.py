"""DeepSeek For VisualStudio integration for OKTIMAS (6626/550) — post-training-rl.

Upstream : https://github.com/zmy15/DeepSeek-for-VisualStudio
License  : MIT
Tier     : native-offline
Ops      : demo | config_review | train_plan | loss | dataset_audit | grpo

What OKTIMAS does with it: AI coding agent for Visual Studio 2022/2026 — chat, inline completion, and five autonomous agents that explore, plan, patch, and verify builds. Works with the official DeepSeek API or any OpenAI-compatible endpoint.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6626, 'slug': 'zmy15/DeepSeek-for-VisualStudio', 'name': 'DeepSeek For VisualStudio', 'license': 'MIT', 'domain': 'post-training-rl', 'summary': 'AI coding agent for Visual Studio 2022/2026 — chat, inline completion, and five autonomous agents that explore, plan, patch, and verify builds. Works with the official DeepSeek API or any OpenAI-compatible endpoint.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_zmy15_deepseek_for_visualstudio_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def zmy15_deepseek_for_visualstudio_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def zmy15_deepseek_for_visualstudio_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def zmy15_deepseek_for_visualstudio_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def zmy15_deepseek_for_visualstudio_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_zmy15_deepseek_for_visualstudio_available",
    "zmy15_deepseek_for_visualstudio_get_info",
    "zmy15_deepseek_for_visualstudio_memory_add",
    "zmy15_deepseek_for_visualstudio_memory_search",
    "zmy15_deepseek_for_visualstudio_run",
]
