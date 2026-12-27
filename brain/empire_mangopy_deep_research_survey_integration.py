"""Deep Research Survey integration for OKTIMAS (10941/550) — rag-graph.

Upstream : https://github.com/mangopy/Deep-Research-Survey
License  : unverified
Tier     : native-offline
Ops      : demo | route | rank | chunk | graph_extract

What OKTIMAS does with it: A Systematic Survey of Deep Research.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 10941, 'slug': 'mangopy/Deep-Research-Survey', 'name': 'Deep Research Survey', 'license': 'unverified', 'domain': 'rag-graph', 'summary': 'A Systematic Survey of Deep Research.', 'link_status': 'ok', 'license_verified': False, 'license_detail': ''}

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


def is_mangopy_deep_research_survey_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def mangopy_deep_research_survey_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def mangopy_deep_research_survey_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def mangopy_deep_research_survey_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def mangopy_deep_research_survey_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_mangopy_deep_research_survey_available",
    "mangopy_deep_research_survey_get_info",
    "mangopy_deep_research_survey_memory_add",
    "mangopy_deep_research_survey_memory_search",
    "mangopy_deep_research_survey_run",
]
