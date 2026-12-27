"""Zh Tw Writing integration for OKTIMAS (5871/550) — prompt-optimization.

Upstream : https://github.com/LCY000/zh-tw-writing
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: 讓 AI 寫出的中文讀起來像人寫的，像是減少分號和句號出現頻率、避開 AI 腔和翻譯腔等功能，附檢查腳本。支援 Claude、Codex 與 ChatGPT。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5871, 'slug': 'LCY000/zh-tw-writing', 'name': 'Zh Tw Writing', 'license': 'Apache-2.0', 'domain': 'prompt-optimization', 'summary': '讓 AI 寫出的中文讀起來像人寫的，像是減少分號和句號出現頻率、避開 AI 腔和翻譯腔等功能，附檢查腳本。支援 Claude、Codex 與 ChatGPT。.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_lcy000_zh_tw_writing_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def lcy000_zh_tw_writing_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def lcy000_zh_tw_writing_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def lcy000_zh_tw_writing_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def lcy000_zh_tw_writing_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_lcy000_zh_tw_writing_available",
    "lcy000_zh_tw_writing_get_info",
    "lcy000_zh_tw_writing_memory_add",
    "lcy000_zh_tw_writing_memory_search",
    "lcy000_zh_tw_writing_run",
]
