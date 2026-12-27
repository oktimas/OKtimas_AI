"""Neuro Book integration for OKTIMAS (3651/550) — agent-architecture.

Upstream : https://github.com/notnotype/neuro-book
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: 一款专为长篇小说打造的创意写作 IDE：一切皆插件。集成 Markdown 工作台、事件溯源世界观引擎、情节追踪以及 Agent 辅助编辑工作流。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3651, 'slug': 'notnotype/neuro-book', 'name': 'Neuro Book', 'license': 'AGPL-3.0', 'domain': 'agent-architecture', 'summary': '一款专为长篇小说打造的创意写作 IDE：一切皆插件。集成 Markdown 工作台、事件溯源世界观引擎、情节追踪以及 Agent 辅助编辑工作流。.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GNU Affero General Public License v3.0'}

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


def is_notnotype_neuro_book_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def notnotype_neuro_book_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def notnotype_neuro_book_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def notnotype_neuro_book_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def notnotype_neuro_book_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_notnotype_neuro_book_available",
    "notnotype_neuro_book_get_info",
    "notnotype_neuro_book_memory_add",
    "notnotype_neuro_book_memory_search",
    "notnotype_neuro_book_run",
]
