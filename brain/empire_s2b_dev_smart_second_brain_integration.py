"""Smart Second Brain integration for OKTIMAS (3513/550) — rag-graph.

Upstream : https://github.com/s2b-dev/smart-second-brain
License  : MIT
Tier     : native-offline
Ops      : demo | route | rank | chunk | graph_extract

What OKTIMAS does with it: A free, open-source Obsidian plugin that makes your vault smarter: better search, an interactive knowledge graph, and an AI assistant that knows your notes.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3513, 'slug': 's2b-dev/smart-second-brain', 'name': 'Smart Second Brain', 'license': 'MIT', 'domain': 'rag-graph', 'summary': 'A free, open-source Obsidian plugin that makes your vault smarter: better search, an interactive knowledge graph, and an AI assistant that knows your notes.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_s2b_dev_smart_second_brain_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def s2b_dev_smart_second_brain_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def s2b_dev_smart_second_brain_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def s2b_dev_smart_second_brain_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def s2b_dev_smart_second_brain_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_s2b_dev_smart_second_brain_available",
    "s2b_dev_smart_second_brain_get_info",
    "s2b_dev_smart_second_brain_memory_add",
    "s2b_dev_smart_second_brain_memory_search",
    "s2b_dev_smart_second_brain_run",
]
