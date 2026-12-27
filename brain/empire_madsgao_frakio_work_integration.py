"""Frakio Work integration for OKTIMAS (6006/550) — agent-society.

Upstream : https://github.com/MadsGao/frakio-work
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | plan | score | vote | episode_stats

What OKTIMAS does with it: Frakio Work - 终极缝合 AI 工作台，致力于在一个对话中丝滑调用多 Agent 协作。Hermes 和 Pi 双重内核，Hermes管生活长期记忆进化，Pi 管编码等复杂任务.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6006, 'slug': 'MadsGao/frakio-work', 'name': 'Frakio Work', 'license': 'NOASSERTION', 'domain': 'agent-society', 'summary': 'Frakio Work - 终极缝合 AI 工作台，致力于在一个对话中丝滑调用多 Agent 协作。Hermes 和 Pi 双重内核，Hermes管生活长期记忆进化，Pi 管编码等复杂任务.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_madsgao_frakio_work_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def madsgao_frakio_work_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def madsgao_frakio_work_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def madsgao_frakio_work_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def madsgao_frakio_work_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_madsgao_frakio_work_available",
    "madsgao_frakio_work_get_info",
    "madsgao_frakio_work_memory_add",
    "madsgao_frakio_work_memory_search",
    "madsgao_frakio_work_run",
]
