"""NLP Knowledge Graph integration for OKTIMAS (427 · lihanghang/NLP-Knowledge-Graph) — knowledge-ontology.

Upstream : https://github.com/lihanghang/NLP-Knowledge-Graph
License  : MIT
Tier     : native-offline
Ops      : demo | ontology_check | concept_relate | schema_map

What OKTIMAS does with it: NLP Knowledge Graph (lihanghang) — ontology checks, concept relations and schema maps.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'lihanghang/NLP-Knowledge-Graph', 'name': 'NLP Knowledge Graph', 'license': 'MIT', 'domain': 'knowledge-ontology', 'summary': 'NLP Knowledge Graph (lihanghang) — ontology checks, concept relations and schema maps.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 427, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/lihanghang/NLP-Knowledge-Graph', 'stars': 1781, 'language': 'JavaScript', 'size_kb': 566412, 'default_branch': 'master', 'pushed_at': '2026-12-16T18:36:28Z', 'archived': False, 'w2': True, 'num': 10748}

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


def is_lihanghang_nlp_knowledge_graph_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def lihanghang_nlp_knowledge_graph_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def lihanghang_nlp_knowledge_graph_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def lihanghang_nlp_knowledge_graph_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def lihanghang_nlp_knowledge_graph_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_lihanghang_nlp_knowledge_graph_available", "lihanghang_nlp_knowledge_graph_get_info",
    "lihanghang_nlp_knowledge_graph_memory_add", "lihanghang_nlp_knowledge_graph_memory_search", "lihanghang_nlp_knowledge_graph_run",
]
