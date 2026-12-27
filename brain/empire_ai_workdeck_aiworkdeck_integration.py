"""Aiworkdeck integration for OKTIMAS (6995/550) — rag-graph.

Upstream : https://github.com/AI-WorkDeck/aiworkdeck
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | route | rank | chunk | graph_extract

What OKTIMAS does with it: Open-source AI workspace for legal & document work: native Word tracked changes, linked sources, Git history, local MCP server & plugin SDK. 开源法律 AI 文档工作台.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6995, 'slug': 'AI-WorkDeck/aiworkdeck', 'name': 'Aiworkdeck', 'license': 'AGPL-3.0', 'domain': 'rag-graph', 'summary': 'Open-source AI workspace for legal & document work: native Word tracked changes, linked sources, Git history, local MCP server & plugin SDK. 开源法律 AI 文档工作台.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GNU Affero General Public License v3.0'}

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


def is_ai_workdeck_aiworkdeck_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def ai_workdeck_aiworkdeck_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def ai_workdeck_aiworkdeck_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def ai_workdeck_aiworkdeck_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def ai_workdeck_aiworkdeck_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_ai_workdeck_aiworkdeck_available",
    "ai_workdeck_aiworkdeck_get_info",
    "ai_workdeck_aiworkdeck_memory_add",
    "ai_workdeck_aiworkdeck_memory_search",
    "ai_workdeck_aiworkdeck_run",
]
