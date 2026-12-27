"""Awesome Legal AI Zh integration for OKTIMAS (6998/550) — prompt-optimization.

Upstream : https://github.com/lilialla/awesome-legal-ai-zh
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: 📚 给中国律师/法务的一站式开源 AI 工具地图｜200+ 个 gh 核验开源仓·按工作场景分类·能否商用标注｜awesome list.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6998, 'slug': 'lilialla/awesome-legal-ai-zh', 'name': 'Awesome Legal AI Zh', 'license': 'NOASSERTION', 'domain': 'prompt-optimization', 'summary': '📚 给中国律师/法务的一站式开源 AI 工具地图｜200+ 个 gh 核验开源仓·按工作场景分类·能否商用标注｜awesome list.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_lilialla_awesome_legal_ai_zh_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def lilialla_awesome_legal_ai_zh_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def lilialla_awesome_legal_ai_zh_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def lilialla_awesome_legal_ai_zh_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def lilialla_awesome_legal_ai_zh_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_lilialla_awesome_legal_ai_zh_available",
    "lilialla_awesome_legal_ai_zh_get_info",
    "lilialla_awesome_legal_ai_zh_memory_add",
    "lilialla_awesome_legal_ai_zh_memory_search",
    "lilialla_awesome_legal_ai_zh_run",
]
