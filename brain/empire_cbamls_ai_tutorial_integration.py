"""AI Tutorial integration for OKTIMAS (3021/550) — learning-corpus.

Upstream : https://github.com/cbamls/AI_Tutorial
License  : unverified
Tier     : native-offline
Ops      : demo | study_plan | curriculum_map | corpus_audit | exercise_plan

What OKTIMAS does with it: AI practice notes, latest papers and real industry lessons.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3021, 'slug': 'cbamls/AI_Tutorial', 'name': 'AI Tutorial', 'license': 'unverified', 'domain': 'learning-corpus', 'summary': 'AI practice notes, latest papers and real industry lessons.', 'extra_ops': ['study_plan'], 'link_status': 'ok', 'license_verified': False, 'license_detail': ''}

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


def is_cbamls_ai_tutorial_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def cbamls_ai_tutorial_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def cbamls_ai_tutorial_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def cbamls_ai_tutorial_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def cbamls_ai_tutorial_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_cbamls_ai_tutorial_available",
    "cbamls_ai_tutorial_get_info",
    "cbamls_ai_tutorial_memory_add",
    "cbamls_ai_tutorial_memory_search",
    "cbamls_ai_tutorial_run",
]
