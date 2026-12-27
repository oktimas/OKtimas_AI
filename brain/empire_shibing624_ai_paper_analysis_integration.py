"""AI Paper Analysis integration for OKTIMAS (6568/550) — rag-graph.

Upstream : https://github.com/shibing624/ai-paper-analysis
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | route | rank | chunk | graph_extract

What OKTIMAS does with it: Daily in-depth Chinese analyses of frontier AI research papers, including topics such as LLMs, agents, RAG, and RL. AI 前沿论文中文深度解读.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6568, 'slug': 'shibing624/ai-paper-analysis', 'name': 'AI Paper Analysis', 'license': 'Apache-2.0', 'domain': 'rag-graph', 'summary': 'Daily in-depth Chinese analyses of frontier AI research papers, including topics such as LLMs, agents, RAG, and RL. AI 前沿论文中文深度解读.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_shibing624_ai_paper_analysis_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def shibing624_ai_paper_analysis_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def shibing624_ai_paper_analysis_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def shibing624_ai_paper_analysis_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def shibing624_ai_paper_analysis_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_shibing624_ai_paper_analysis_available",
    "shibing624_ai_paper_analysis_get_info",
    "shibing624_ai_paper_analysis_memory_add",
    "shibing624_ai_paper_analysis_memory_search",
    "shibing624_ai_paper_analysis_run",
]
