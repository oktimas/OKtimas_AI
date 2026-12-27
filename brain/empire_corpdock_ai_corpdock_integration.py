"""Corpdock integration for OKTIMAS (6445/550) — rag-graph.

Upstream : https://github.com/corpdock-ai/corpdock
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | route | rank | chunk | graph_extract

What OKTIMAS does with it: CorpDock (企坞) — 面向中小企业的轻量开源企业级 AI Agent 工作台｜2C4G 单机 Docker 3分钟部署 · 飞书/钉钉/企微三端融合 · 多模型/Ollama · 79% KV缓存 · 10接口可插拔 · 通用HITL审批 | Self-Hosted Enterprise AI Agent.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6445, 'slug': 'corpdock-ai/corpdock', 'name': 'Corpdock', 'license': 'NOASSERTION', 'domain': 'rag-graph', 'summary': 'CorpDock (企坞) — 面向中小企业的轻量开源企业级 AI Agent 工作台｜2C4G 单机 Docker 3分钟部署 · 飞书/钉钉/企微三端融合 · 多模型/Ollama · 79% KV缓存 · 10接口可插拔 · 通用HITL审批 | Self-Hosted Enterprise AI Agent.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_corpdock_ai_corpdock_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def corpdock_ai_corpdock_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def corpdock_ai_corpdock_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def corpdock_ai_corpdock_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def corpdock_ai_corpdock_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_corpdock_ai_corpdock_available",
    "corpdock_ai_corpdock_get_info",
    "corpdock_ai_corpdock_memory_add",
    "corpdock_ai_corpdock_memory_search",
    "corpdock_ai_corpdock_run",
]
