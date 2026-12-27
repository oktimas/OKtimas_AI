"""SolidGPT integration for OKTIMAS (415 · AI-Citizen/SolidGPT) — code-intel.

Upstream : https://github.com/AI-Citizen/SolidGPT
License  : CC-BY-4.0
Tier     : native-offline
Ops      : demo | symbol_index | refs | ast_query | rewrite_plan | lsp_capabilities | code_search

What OKTIMAS does with it: Developer AI Persona Search Agent — symbol indexing, AST queries and code search.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'AI-Citizen/SolidGPT', 'name': 'SolidGPT', 'license': 'CC-BY-4.0', 'domain': 'code-intel', 'summary': 'Developer AI Persona Search Agent — symbol indexing, AST queries and code search.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'Creative Commons Attribution 4.0 International', 'link_status': 'ok', 'user_num': 415, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/AI-Citizen/SolidGPT', 'stars': 1795, 'language': 'Python', 'size_kb': 27304, 'default_branch': 'main', 'pushed_at': '2025-01-12T04:58:38Z', 'archived': False, 'w2': True, 'num': 10737}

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


def is_ai_citizen_solidgpt_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def ai_citizen_solidgpt_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def ai_citizen_solidgpt_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def ai_citizen_solidgpt_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def ai_citizen_solidgpt_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_ai_citizen_solidgpt_available", "ai_citizen_solidgpt_get_info",
    "ai_citizen_solidgpt_memory_add", "ai_citizen_solidgpt_memory_search", "ai_citizen_solidgpt_run",
]
