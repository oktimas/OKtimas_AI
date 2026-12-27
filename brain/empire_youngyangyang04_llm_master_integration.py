"""LLM Master integration for OKTIMAS (348 · youngyangyang04/llm-master) — learning-corpus.

Upstream : https://github.com/youngyangyang04/llm-master
License  : MIT
Tier     : native-offline
Ops      : demo | curriculum_map | study_plan | corpus_audit | exercise_plan

What OKTIMAS does with it: 大模型（LLM）全栈学习路线与中文教程 ：覆盖 Prompt Engineering、RAG、AI Agent、MCP、微调、模型部署、Transformer、AI 编程与大厂面试，从入门到生产实践。 — curriculum maps, study plans and corpus audits.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'youngyangyang04/llm-master', 'name': 'LLM Master', 'license': 'MIT', 'domain': 'learning-corpus', 'summary': '大模型（LLM）全栈学习路线与中文教程 ：覆盖 Prompt Engineering、RAG、AI Agent、MCP、微调、模型部署、Transformer、AI 编程与大厂面试，从入门到生产实践。 — curriculum maps, study plans and corpus audits.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 348, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/youngyangyang04/llm-master', 'stars': 1921, 'language': '', 'size_kb': 2363, 'default_branch': 'main', 'pushed_at': '2026-11-11T09:06:57Z', 'archived': False, 'w2': True, 'num': 10673}

SLUG = SPEC["slug"]
SLUG_ID = _er.slug_of(SPEC)
INFO = {
    "name": SPEC["name"],
    "slug": SLUG,
    "url": SPEC.get("url", ""),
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
    "stars": SPEC.get("stars", 0),
    "language": SPEC.get("language", ""),
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_youngyangyang04_llm_master_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def youngyangyang04_llm_master_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def youngyangyang04_llm_master_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def youngyangyang04_llm_master_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def youngyangyang04_llm_master_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_youngyangyang04_llm_master_available", "youngyangyang04_llm_master_get_info",
    "youngyangyang04_llm_master_memory_add", "youngyangyang04_llm_master_memory_search", "youngyangyang04_llm_master_run",
]
