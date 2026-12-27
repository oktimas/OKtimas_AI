"""Wikidata-Toolkit integration for OKTIMAS (313/550) — rag-graph.

Upstream : https://github.com/Wikidata/Wikidata-Toolkit
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | sparql | graph_extract | logical_form | route | rank | chunk

What OKTIMAS does with it: Wikidata-Toolkit (Wikidata) — rag-graph integration: OKTIMAS-native ops over the paper/API contract, with memory.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 313, 'slug': 'Wikidata/Wikidata-Toolkit', 'name': 'Wikidata-Toolkit', 'license': 'Apache-2.0', 'domain': 'rag-graph', 'summary': 'Wikidata-Toolkit (Wikidata) — rag-graph integration: OKTIMAS-native ops over the paper/API contract, with memory.', 'extra_ops': ['sparql', 'graph_extract', 'logical_form'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE.txt)'}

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


def is_wikidata_wikidata_toolkit_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def wikidata_wikidata_toolkit_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def wikidata_wikidata_toolkit_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def wikidata_wikidata_toolkit_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def wikidata_wikidata_toolkit_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_wikidata_wikidata_toolkit_available",
    "wikidata_wikidata_toolkit_get_info",
    "wikidata_wikidata_toolkit_memory_add",
    "wikidata_wikidata_toolkit_memory_search",
    "wikidata_wikidata_toolkit_run",
]
