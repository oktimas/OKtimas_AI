"""Zhixin Companion integration for OKTIMAS (7436/550) — agent-architecture.

Upstream : https://github.com/LotusDecoder/zhixin-companion
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: 面向个人自我记录、复盘和认知梳理的伙伴型-提示词及agent配置文件：从具体线索出发，区分事实、感受和解释，在共情的同时保留现实检验。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7436, 'slug': 'LotusDecoder/zhixin-companion', 'name': 'Zhixin Companion', 'license': 'NOASSERTION', 'domain': 'agent-architecture', 'summary': '面向个人自我记录、复盘和认知梳理的伙伴型-提示词及agent配置文件：从具体线索出发，区分事实、感受和解释，在共情的同时保留现实检验。.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_lotusdecoder_zhixin_companion_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def lotusdecoder_zhixin_companion_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def lotusdecoder_zhixin_companion_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def lotusdecoder_zhixin_companion_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def lotusdecoder_zhixin_companion_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_lotusdecoder_zhixin_companion_available",
    "lotusdecoder_zhixin_companion_get_info",
    "lotusdecoder_zhixin_companion_memory_add",
    "lotusdecoder_zhixin_companion_memory_search",
    "lotusdecoder_zhixin_companion_run",
]
