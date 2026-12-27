"""JobMatch AI integration for OKTIMAS (9533/550) — prompt-optimization.

Upstream : https://github.com/FelixNg1022/JobMatch-AI
License  : unverified
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: AI-powered job matching agent using CoreSpeed's Zypher framework. Analyzes JD-resume fit, finds matching jobs, and provides actionable insights.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9533, 'slug': 'FelixNg1022/JobMatch-AI', 'name': 'JobMatch AI', 'license': 'unverified', 'domain': 'prompt-optimization', 'summary': "AI-powered job matching agent using CoreSpeed's Zypher framework. Analyzes JD-resume fit, finds matching jobs, and provides actionable insights.", 'link_status': 'ok', 'license_verified': False, 'license_detail': ''}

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


def is_felixng1022_jobmatch_ai_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def felixng1022_jobmatch_ai_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def felixng1022_jobmatch_ai_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def felixng1022_jobmatch_ai_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def felixng1022_jobmatch_ai_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_felixng1022_jobmatch_ai_available",
    "felixng1022_jobmatch_ai_get_info",
    "felixng1022_jobmatch_ai_memory_add",
    "felixng1022_jobmatch_ai_memory_search",
    "felixng1022_jobmatch_ai_run",
]
