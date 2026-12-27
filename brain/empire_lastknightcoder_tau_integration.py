"""Tau integration for OKTIMAS (4605/550) — rag-graph.

Upstream : https://github.com/LastKnightCoder/tau
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | route | rank | chunk | graph_extract

What OKTIMAS does with it: 本地优先的个人知识工作台：所见即所得 Markdown、白板、数据库、知识地图与 AI | Local-first personal knowledge workspace with WYSIWYG Markdown, whiteboard, database, knowledge graph & AI.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4605, 'slug': 'LastKnightCoder/tau', 'name': 'Tau', 'license': 'NOASSERTION', 'domain': 'rag-graph', 'summary': '本地优先的个人知识工作台：所见即所得 Markdown、白板、数据库、知识地图与 AI | Local-first personal knowledge workspace with WYSIWYG Markdown, whiteboard, database, knowledge graph & AI.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_lastknightcoder_tau_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def lastknightcoder_tau_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def lastknightcoder_tau_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def lastknightcoder_tau_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def lastknightcoder_tau_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_lastknightcoder_tau_available",
    "lastknightcoder_tau_get_info",
    "lastknightcoder_tau_memory_add",
    "lastknightcoder_tau_memory_search",
    "lastknightcoder_tau_run",
]
