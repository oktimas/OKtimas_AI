"""Novel Studio integration for OKTIMAS (6331/550) — rag-graph.

Upstream : https://github.com/Xiaoyangy/novel-studio
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | route | rank | chunk | graph_extract

What OKTIMAS does with it: 开源、本地优先的 AI 长篇小说创作引擎：多智能体世界推演、按弧规划、RAG 长程记忆、逐章审核与断点恢复 | Open-source AI novel generator for long-form fiction.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6331, 'slug': 'Xiaoyangy/novel-studio', 'name': 'Novel Studio', 'license': 'Apache-2.0', 'domain': 'rag-graph', 'summary': '开源、本地优先的 AI 长篇小说创作引擎：多智能体世界推演、按弧规划、RAG 长程记忆、逐章审核与断点恢复 | Open-source AI novel generator for long-form fiction.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_xiaoyangy_novel_studio_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def xiaoyangy_novel_studio_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def xiaoyangy_novel_studio_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def xiaoyangy_novel_studio_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def xiaoyangy_novel_studio_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_xiaoyangy_novel_studio_available",
    "xiaoyangy_novel_studio_get_info",
    "xiaoyangy_novel_studio_memory_add",
    "xiaoyangy_novel_studio_memory_search",
    "xiaoyangy_novel_studio_run",
]
