"""ToG integration for OKTIMAS (293/550) — rag-graph.

Upstream : https://github.com/IDEA-FinAI/ToG
License  : unverified
Tier     : native-offline
Ops      : demo | graph_extract | route | rank | chunk

What OKTIMAS does with it: think-on-graph KG reasoning; OKTIMAS gets KG traversal ops.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 293, 'slug': 'IDEA-FinAI/ToG', 'name': 'ToG', 'license': 'unverified', 'domain': 'rag-graph', 'summary': 'think-on-graph KG reasoning; OKTIMAS gets KG traversal ops.', 'extra_ops': ['graph_extract', 'route', 'rank'], 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_idea_finai_tog_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def idea_finai_tog_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def idea_finai_tog_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def idea_finai_tog_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def idea_finai_tog_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_idea_finai_tog_available",
    "idea_finai_tog_get_info",
    "idea_finai_tog_memory_add",
    "idea_finai_tog_memory_search",
    "idea_finai_tog_run",
]
