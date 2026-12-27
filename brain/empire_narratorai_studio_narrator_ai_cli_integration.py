"""Narrator AI CLI integration for OKTIMAS (6210/550) — prompt-optimization.

Upstream : https://github.com/NarratorAI-Studio/narrator-ai-cli
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: AI 解说大师 — CLI 客户端；用于终端调用视频解说生成 API.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6210, 'slug': 'NarratorAI-Studio/narrator-ai-cli', 'name': 'Narrator AI CLI', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': 'AI 解说大师 — CLI 客户端；用于终端调用视频解说生成 API.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_narratorai_studio_narrator_ai_cli_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def narratorai_studio_narrator_ai_cli_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def narratorai_studio_narrator_ai_cli_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def narratorai_studio_narrator_ai_cli_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def narratorai_studio_narrator_ai_cli_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_narratorai_studio_narrator_ai_cli_available",
    "narratorai_studio_narrator_ai_cli_get_info",
    "narratorai_studio_narrator_ai_cli_memory_add",
    "narratorai_studio_narrator_ai_cli_memory_search",
    "narratorai_studio_narrator_ai_cli_run",
]
