"""Viral Topic Distill integration for OKTIMAS (6809/550) — prompt-optimization.

Upstream : https://github.com/lonely-dance-lab/viral-topic-distill
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: 找爆款、出选题、复刻同款：搜集 YouTube、TikTok、Reddit、X、小红书、抖音的爆款和热评，一键出带依据的选题；看中的爆款粘贴链接就能复刻。网页版 + Agent skill。在线使用：https://topic.aigce.com.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6809, 'slug': 'lonely-dance-lab/viral-topic-distill', 'name': 'Viral Topic Distill', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': '找爆款、出选题、复刻同款：搜集 YouTube、TikTok、Reddit、X、小红书、抖音的爆款和热评，一键出带依据的选题；看中的爆款粘贴链接就能复刻。网页版 + Agent skill。在线使用：https://topic.aigce.com.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_lonely_dance_lab_viral_topic_distill_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def lonely_dance_lab_viral_topic_distill_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def lonely_dance_lab_viral_topic_distill_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def lonely_dance_lab_viral_topic_distill_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def lonely_dance_lab_viral_topic_distill_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_lonely_dance_lab_viral_topic_distill_available",
    "lonely_dance_lab_viral_topic_distill_get_info",
    "lonely_dance_lab_viral_topic_distill_memory_add",
    "lonely_dance_lab_viral_topic_distill_memory_search",
    "lonely_dance_lab_viral_topic_distill_run",
]
