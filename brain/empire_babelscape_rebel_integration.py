"""REBEL integration for OKTIMAS (1648/550) — text-analytics.

Upstream : https://github.com/Babelscape/rebel
License  : unverified
Tier     : native-offline
Ops      : demo | keyphrase_plan | dedup_plan | topic_plan | sentiment_plan | spell_plan | language_check

What OKTIMAS does with it: Relation extraction model that outputs knowledge-graph triples.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1648, 'slug': 'Babelscape/rebel', 'name': 'REBEL', 'license': 'unverified', 'domain': 'text-analytics', 'summary': 'Relation extraction model that outputs knowledge-graph triples.', 'extra_ops': ['keyphrase_plan', 'dedup_plan'], 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_babelscape_rebel_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def babelscape_rebel_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def babelscape_rebel_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def babelscape_rebel_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def babelscape_rebel_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_babelscape_rebel_available",
    "babelscape_rebel_get_info",
    "babelscape_rebel_memory_add",
    "babelscape_rebel_memory_search",
    "babelscape_rebel_run",
]
