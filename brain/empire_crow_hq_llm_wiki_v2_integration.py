"""LLM Wiki V2 integration for OKTIMAS (11456/550) — memory.

Upstream : https://github.com/crow-hq/llm-wiki-v2
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | rank | chunk | temporal | compress

What OKTIMAS does with it: An LLM wiki for your documents and your agents' memory, as linked Markdown notes you can open and edit. A small classifier decides where each thing is filed and what it merges into; the LLM only writes. Filing takes 63% fewer LLM tokens…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 11456, 'slug': 'crow-hq/llm-wiki-v2', 'name': 'LLM Wiki V2', 'license': 'AGPL-3.0', 'domain': 'memory', 'summary': "An LLM wiki for your documents and your agents' memory, as linked Markdown notes you can open and edit. A small classifier decides where each thing is filed and what it merges into; the LLM only writes. Filing takes 63% fewer LLM tokens…", 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GNU Affero General Public License v3.0'}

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


def is_crow_hq_llm_wiki_v2_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def crow_hq_llm_wiki_v2_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def crow_hq_llm_wiki_v2_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def crow_hq_llm_wiki_v2_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def crow_hq_llm_wiki_v2_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_crow_hq_llm_wiki_v2_available",
    "crow_hq_llm_wiki_v2_get_info",
    "crow_hq_llm_wiki_v2_memory_add",
    "crow_hq_llm_wiki_v2_memory_search",
    "crow_hq_llm_wiki_v2_run",
]
