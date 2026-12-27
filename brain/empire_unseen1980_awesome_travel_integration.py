"""awesome-travel integration for OKTIMAS (8666/550) — learning-corpus.

Upstream : https://github.com/unseen1980/awesome-travel
License  : MIT
Tier     : native-offline
Ops      : demo | curriculum_map | study_plan | corpus_audit | exercise_plan

What OKTIMAS does with it: awesome-travel (unseen1980) — index plan, link/licence check and topic-coverage matrix.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8666, 'slug': 'unseen1980/awesome-travel', 'name': 'awesome-travel', 'license': 'MIT', 'domain': 'learning-corpus', 'summary': 'awesome-travel (unseen1980) — index plan, link/licence check and topic-coverage matrix.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENCE)'}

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


def is_unseen1980_awesome_travel_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def unseen1980_awesome_travel_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def unseen1980_awesome_travel_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def unseen1980_awesome_travel_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def unseen1980_awesome_travel_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_unseen1980_awesome_travel_available",
    "unseen1980_awesome_travel_get_info",
    "unseen1980_awesome_travel_memory_add",
    "unseen1980_awesome_travel_memory_search",
    "unseen1980_awesome_travel_run",
]
