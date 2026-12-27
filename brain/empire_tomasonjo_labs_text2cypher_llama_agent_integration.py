"""Text2cypher Llama Agent integration for OKTIMAS (5799/550) — rag-graph.

Upstream : https://github.com/tomasonjo-labs/text2cypher_llama_agent
License  : MIT
Tier     : native-offline
Ops      : demo | route | rank | chunk | graph_extract

What OKTIMAS does with it: A collection of LlamaIndex Workflows-powered agents that convert natural language to Cypher queries designed to retrieve information from a Neo4j database to answer the question with included benchmark data.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5799, 'slug': 'tomasonjo-labs/text2cypher_llama_agent', 'name': 'Text2cypher Llama Agent', 'license': 'MIT', 'domain': 'rag-graph', 'summary': 'A collection of LlamaIndex Workflows-powered agents that convert natural language to Cypher queries designed to retrieve information from a Neo4j database to answer the question with included benchmark data.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_tomasonjo_labs_text2cypher_llama_agent_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def tomasonjo_labs_text2cypher_llama_agent_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def tomasonjo_labs_text2cypher_llama_agent_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def tomasonjo_labs_text2cypher_llama_agent_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def tomasonjo_labs_text2cypher_llama_agent_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_tomasonjo_labs_text2cypher_llama_agent_available",
    "tomasonjo_labs_text2cypher_llama_agent_get_info",
    "tomasonjo_labs_text2cypher_llama_agent_memory_add",
    "tomasonjo_labs_text2cypher_llama_agent_memory_search",
    "tomasonjo_labs_text2cypher_llama_agent_run",
]
