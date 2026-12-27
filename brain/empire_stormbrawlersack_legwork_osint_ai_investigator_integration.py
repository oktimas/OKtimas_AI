"""Legwork OSINT AI Investigator integration for OKTIMAS (4559/550) — agent-architecture.

Upstream : https://github.com/StormBrawlerSack/legwork-osint-ai-investigator
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: AI OSINT investigator for Windows: ask a question in plain words and get an answer built from public sources, with a source on every sentence.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4559, 'slug': 'StormBrawlerSack/legwork-osint-ai-investigator', 'name': 'Legwork OSINT AI Investigator', 'license': 'MIT', 'domain': 'agent-architecture', 'summary': 'AI OSINT investigator for Windows: ask a question in plain words and get an answer built from public sources, with a source on every sentence.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_stormbrawlersack_legwork_osint_ai_investigator_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def stormbrawlersack_legwork_osint_ai_investigator_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def stormbrawlersack_legwork_osint_ai_investigator_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def stormbrawlersack_legwork_osint_ai_investigator_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def stormbrawlersack_legwork_osint_ai_investigator_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_stormbrawlersack_legwork_osint_ai_investigator_available",
    "stormbrawlersack_legwork_osint_ai_investigator_get_info",
    "stormbrawlersack_legwork_osint_ai_investigator_memory_add",
    "stormbrawlersack_legwork_osint_ai_investigator_memory_search",
    "stormbrawlersack_legwork_osint_ai_investigator_run",
]
