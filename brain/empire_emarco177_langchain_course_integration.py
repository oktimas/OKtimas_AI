"""Langchain Course integration for OKTIMAS (378 · emarco177/langchain-course) — learning-corpus.

Upstream : https://github.com/emarco177/langchain-course
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | curriculum_map | study_plan | corpus_audit | exercise_plan

What OKTIMAS does with it: A project-based course repository for developing AI agents using LangChain v1+ and LangGraph: search agents, RAG systems, reflection agents, and code interpreters. — curriculum maps, study plans and corpus audits.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'emarco177/langchain-course', 'name': 'Langchain Course', 'license': 'Apache-2.0', 'domain': 'learning-corpus', 'summary': 'A project-based course repository for developing AI agents using LangChain v1+ and LangGraph: search agents, RAG systems, reflection agents, and code interpreters. — curriculum maps, study plans and corpus audits.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'Apache License 2.0', 'link_status': 'ok', 'user_num': 378, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/emarco177/langchain-course', 'stars': 1855, 'language': '', 'size_kb': 5332, 'default_branch': 'main', 'pushed_at': '2026-12-19T14:57:15Z', 'archived': False, 'w2': True, 'num': 10702}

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


def is_emarco177_langchain_course_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def emarco177_langchain_course_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def emarco177_langchain_course_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def emarco177_langchain_course_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def emarco177_langchain_course_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_emarco177_langchain_course_available", "emarco177_langchain_course_get_info",
    "emarco177_langchain_course_memory_add", "emarco177_langchain_course_memory_search", "emarco177_langchain_course_run",
]
