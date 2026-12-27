"""O1-Journey integration for OKTIMAS (54/550) — test-time-compute.

Upstream : https://github.com/GAIR-NLP/O1-Journey
License  : unverified
Tier     : native-offline
Ops      : demo | curriculum | star_filter | plan | score | vote | compress

What OKTIMAS does with it: journey to replicate o1-style reasoning; OKTIMAS gets reasoning-data recipe.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 54, 'slug': 'GAIR-NLP/O1-Journey', 'name': 'O1-Journey', 'license': 'unverified', 'domain': 'test-time-compute', 'summary': 'journey to replicate o1-style reasoning; OKTIMAS gets reasoning-data recipe.', 'extra_ops': ['curriculum', 'star_filter'], 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_gair_nlp_o1_journey_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def gair_nlp_o1_journey_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def gair_nlp_o1_journey_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def gair_nlp_o1_journey_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def gair_nlp_o1_journey_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_gair_nlp_o1_journey_available",
    "gair_nlp_o1_journey_get_info",
    "gair_nlp_o1_journey_memory_add",
    "gair_nlp_o1_journey_memory_search",
    "gair_nlp_o1_journey_run",
]
