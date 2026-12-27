"""comet-atomic-2020 integration for OKTIMAS (311/550) — rag-graph.

Upstream : https://github.com/allenai/comet-atomic-2020
License  : unverified
Tier     : native-offline
Ops      : demo | logical_form | graph_extract | score | route | rank | chunk

What OKTIMAS does with it: comet-atomic-2020 (allenai) — rag-graph integration: OKTIMAS-native ops over the paper/API contract, with memory.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 311, 'slug': 'allenai/comet-atomic-2020', 'name': 'comet-atomic-2020', 'license': 'unverified', 'domain': 'rag-graph', 'summary': 'comet-atomic-2020 (allenai) — rag-graph integration: OKTIMAS-native ops over the paper/API contract, with memory.', 'extra_ops': ['logical_form', 'graph_extract', 'score'], 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_allenai_comet_atomic_2020_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def allenai_comet_atomic_2020_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def allenai_comet_atomic_2020_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def allenai_comet_atomic_2020_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def allenai_comet_atomic_2020_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_allenai_comet_atomic_2020_available",
    "allenai_comet_atomic_2020_get_info",
    "allenai_comet_atomic_2020_memory_add",
    "allenai_comet_atomic_2020_memory_search",
    "allenai_comet_atomic_2020_run",
]
