"""Sample Getting Started With Strands Agents Course integration for OKTIMAS (6975/550) — rag-graph.

Upstream : https://github.com/aws-samples/sample-getting-started-with-strands-agents-course
License  : MIT-0
Tier     : native-offline
Ops      : demo | route | rank | chunk | graph_extract

What OKTIMAS does with it: Learn to build AI agents with Strands framework. Covers LLM integration via Amazon Bedrock/Anthropic, AWS service connections, tool implementation with MCP/A2A protocols, and agent evaluation using LangFuse/RAGAS.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6975, 'slug': 'aws-samples/sample-getting-started-with-strands-agents-course', 'name': 'Sample Getting Started With Strands Agents Course', 'license': 'MIT-0', 'domain': 'rag-graph', 'summary': 'Learn to build AI agents with Strands framework. Covers LLM integration via Amazon Bedrock/Anthropic, AWS service connections, tool implementation with MCP/A2A protocols, and agent evaluation using LangFuse/RAGAS.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT No Attribution'}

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


def is_aws_samples_sample_getting_started_with_strands_agents_cours_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def aws_samples_sample_getting_started_with_strands_agents_cours_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def aws_samples_sample_getting_started_with_strands_agents_cours_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def aws_samples_sample_getting_started_with_strands_agents_cours_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def aws_samples_sample_getting_started_with_strands_agents_cours_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_aws_samples_sample_getting_started_with_strands_agents_cours_available",
    "aws_samples_sample_getting_started_with_strands_agents_cours_get_info",
    "aws_samples_sample_getting_started_with_strands_agents_cours_memory_add",
    "aws_samples_sample_getting_started_with_strands_agents_cours_memory_search",
    "aws_samples_sample_getting_started_with_strands_agents_cours_run",
]
