"""CHA integration for OKTIMAS (6107/550) — prompt-optimization.

Upstream : https://github.com/Institute4FutureHealth/CHA
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: Conversational Health Agents: A Personalized LLM-powered Agent Framework.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6107, 'slug': 'Institute4FutureHealth/CHA', 'name': 'CHA', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': 'Conversational Health Agents: A Personalized LLM-powered Agent Framework.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_institute4futurehealth_cha_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def institute4futurehealth_cha_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def institute4futurehealth_cha_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def institute4futurehealth_cha_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def institute4futurehealth_cha_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_institute4futurehealth_cha_available",
    "institute4futurehealth_cha_get_info",
    "institute4futurehealth_cha_memory_add",
    "institute4futurehealth_cha_memory_search",
    "institute4futurehealth_cha_run",
]
