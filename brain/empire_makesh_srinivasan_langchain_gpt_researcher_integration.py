"""LangChain GPT Researcher integration for OKTIMAS (4685/550) — agent-architecture.

Upstream : https://github.com/Makesh-Srinivasan/LangChain-GPT-Researcher
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: GPT-Researcher as a LangChain tool to be used in Agents and Chains.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4685, 'slug': 'Makesh-Srinivasan/LangChain-GPT-Researcher', 'name': 'LangChain GPT Researcher', 'license': 'MIT', 'domain': 'agent-architecture', 'summary': 'GPT-Researcher as a LangChain tool to be used in Agents and Chains.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_makesh_srinivasan_langchain_gpt_researcher_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def makesh_srinivasan_langchain_gpt_researcher_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def makesh_srinivasan_langchain_gpt_researcher_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def makesh_srinivasan_langchain_gpt_researcher_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def makesh_srinivasan_langchain_gpt_researcher_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_makesh_srinivasan_langchain_gpt_researcher_available",
    "makesh_srinivasan_langchain_gpt_researcher_get_info",
    "makesh_srinivasan_langchain_gpt_researcher_memory_add",
    "makesh_srinivasan_langchain_gpt_researcher_memory_search",
    "makesh_srinivasan_langchain_gpt_researcher_run",
]
