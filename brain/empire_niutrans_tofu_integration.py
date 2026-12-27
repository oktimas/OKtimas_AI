"""ToFu integration for OKTIMAS (6998/550) — agent-society.

Upstream : https://github.com/NiuTrans/ToFu
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | vote | episode_stats

What OKTIMAS does with it: Self-hosted AI assistant with tool use, multi-agent orchestration, coding copilot and a lightweight Flask + vanilla JS stack.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6998, 'slug': 'NiuTrans/ToFu', 'name': 'ToFu', 'license': 'MIT', 'domain': 'agent-society', 'summary': 'Self-hosted AI assistant with tool use, multi-agent orchestration, coding copilot and a lightweight Flask + vanilla JS stack.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_niutrans_tofu_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def niutrans_tofu_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def niutrans_tofu_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def niutrans_tofu_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def niutrans_tofu_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_niutrans_tofu_available",
    "niutrans_tofu_get_info",
    "niutrans_tofu_memory_add",
    "niutrans_tofu_memory_search",
    "niutrans_tofu_run",
]
