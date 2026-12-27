"""LLM Wiki Compiler integration for OKTIMAS (11 · atomicstrata/llm-wiki-compiler) — rag-graph.

Upstream : https://github.com/atomicstrata/llm-wiki-compiler
License  : MIT
Tier     : native-offline
Ops      : demo | route | rank | chunk | graph_extract

What OKTIMAS does with it: The knowledge compiler. Raw sources in, interlinked wiki out. Inspired by Karpathy's LLM Wiki pattern. — retrieval routing, ranking and graph extraction.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'atomicstrata/llm-wiki-compiler', 'name': 'LLM Wiki Compiler', 'license': 'MIT', 'domain': 'rag-graph', 'summary': "The knowledge compiler. Raw sources in, interlinked wiki out. Inspired by Karpathy's LLM Wiki pattern. — retrieval routing, ranking and graph extraction.", 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 11, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/atomicstrata/llm-wiki-compiler', 'stars': 2337, 'language': 'TypeScript', 'size_kb': 11018, 'default_branch': 'main', 'pushed_at': '2026-12-20T08:05:59Z', 'archived': False, 'w2': True, 'num': 10362}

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


def is_atomicstrata_llm_wiki_compiler_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def atomicstrata_llm_wiki_compiler_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def atomicstrata_llm_wiki_compiler_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def atomicstrata_llm_wiki_compiler_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def atomicstrata_llm_wiki_compiler_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_atomicstrata_llm_wiki_compiler_available", "atomicstrata_llm_wiki_compiler_get_info",
    "atomicstrata_llm_wiki_compiler_memory_add", "atomicstrata_llm_wiki_compiler_memory_search", "atomicstrata_llm_wiki_compiler_run",
]
