"""Tw Legal RAG integration for OKTIMAS (4035/550) — rag-graph.

Upstream : https://github.com/aa0101181514/tw-legal-rag
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | route | rank | chunk | graph_extract

What OKTIMAS does with it: Dr.Legal 法律偵探的台灣法律 MCP 伺服器與 CLI：檢索 2,294 萬筆裁判書、現行法條、行政函釋及勞動裁決，支援全文調閱、審級關聯與引用查核。可連接 Claude、ChatGPT、Gemini CLI、Codex 等 AI 工具；免費使用，需登入帳號。Taiwan legal MCP server & CLI: judgments, statutes, agency rulings and verifiable citations.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4035, 'slug': 'aa0101181514/tw-legal-rag', 'name': 'Tw Legal RAG', 'license': 'NOASSERTION', 'domain': 'rag-graph', 'summary': 'Dr.Legal 法律偵探的台灣法律 MCP 伺服器與 CLI：檢索 2,294 萬筆裁判書、現行法條、行政函釋及勞動裁決，支援全文調閱、審級關聯與引用查核。可連接 Claude、ChatGPT、Gemini CLI、Codex 等 AI 工具；免費使用，需登入帳號。Taiwan legal MCP server & CLI: judgments, statutes, agency rulings and verifiable citations.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_aa0101181514_tw_legal_rag_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def aa0101181514_tw_legal_rag_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def aa0101181514_tw_legal_rag_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def aa0101181514_tw_legal_rag_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def aa0101181514_tw_legal_rag_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_aa0101181514_tw_legal_rag_available",
    "aa0101181514_tw_legal_rag_get_info",
    "aa0101181514_tw_legal_rag_memory_add",
    "aa0101181514_tw_legal_rag_memory_search",
    "aa0101181514_tw_legal_rag_run",
]
