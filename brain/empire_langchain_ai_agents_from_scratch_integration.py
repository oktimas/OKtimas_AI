"""agents-from-scratch integration for OKTIMAS (436/463) — learning-corpus.

Upstream : https://github.com/langchain-ai/agents-from-scratch
License  : MIT (unverified — see license_detail)
Tier     : native-offline
Ops      : demo | curriculum_map | study_plan | corpus_audit | exercise_plan

What OKTIMAS does with it: agents-from-scratch (langchain-ai) — index plan, link/licence check and topic-coverage matrix.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared impl module; no upstream source is
copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 10189, 'slug': 'langchain-ai/agents-from-scratch', 'name': 'agents-from-scratch', 'license': 'MIT', 'domain': 'learning-corpus', 'summary': 'agents-from-scratch (langchain-ai) — index plan, link/licence check and topic-coverage matrix.', 'extra_ops': [], 'link_status': 'ok', 'license_verified': False, 'license_source': 'api-metadata', 'license_detail': '', 'user_num': 436, 'list_id': '650n', 'source': 'user list 650n (2026-12-19)', 'flag': '', 'resolution': 'direct', 'url': 'https://github.com/langchain-ai/agents-from-scratch'}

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
    "license_source": SPEC.get("license_source", "none"),
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_langchain_ai_agents_from_scratch_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def langchain_ai_agents_from_scratch_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def langchain_ai_agents_from_scratch_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def langchain_ai_agents_from_scratch_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def langchain_ai_agents_from_scratch_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_langchain_ai_agents_from_scratch_available",
    "langchain_ai_agents_from_scratch_get_info",
    "langchain_ai_agents_from_scratch_memory_add",
    "langchain_ai_agents_from_scratch_memory_search",
    "langchain_ai_agents_from_scratch_run",
]
