"""first-contributions integration for OKTIMAS (7988/550) — learning-corpus.

Upstream : https://github.com/firstcontributions/first-contributions
License  : MIT
Tier     : native-offline
Ops      : demo | curriculum_map | study_plan | corpus_audit | exercise_plan

What OKTIMAS does with it: first-contributions (firstcontributions) — curriculum map, study plan, corpus audit and exercise ladder over the repo's own structure.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7988, 'slug': 'firstcontributions/first-contributions', 'name': 'first-contributions', 'license': 'MIT', 'domain': 'learning-corpus', 'summary': "first-contributions (firstcontributions) — curriculum map, study plan, corpus audit and exercise ladder over the repo's own structure.", 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_firstcontributions_first_contributions_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def firstcontributions_first_contributions_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def firstcontributions_first_contributions_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def firstcontributions_first_contributions_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def firstcontributions_first_contributions_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_firstcontributions_first_contributions_available",
    "firstcontributions_first_contributions_get_info",
    "firstcontributions_first_contributions_memory_add",
    "firstcontributions_first_contributions_memory_search",
    "firstcontributions_first_contributions_run",
]
