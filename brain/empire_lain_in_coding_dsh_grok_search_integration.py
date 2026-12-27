"""Dsh Grok Search integration for OKTIMAS (6927/550) — rag-graph.

Upstream : https://github.com/Lain-in-coding/dsh-grok-search
License  : MIT
Tier     : native-offline
Ops      : demo | route | rank | chunk | graph_extract

What OKTIMAS does with it: 告别官方搜索扣费！自动接管 DeepSeek Harness 原生 web_search，不走官方付费搜索、不烧模型 Token； Rust 内核驱动，轻快强悍，可视化接入 Grok、Tavily、Exa、TinyFish、Firecrawl，五源无缝兜底。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6927, 'slug': 'Lain-in-coding/dsh-grok-search', 'name': 'Dsh Grok Search', 'license': 'MIT', 'domain': 'rag-graph', 'summary': '告别官方搜索扣费！自动接管 DeepSeek Harness 原生 web_search，不走官方付费搜索、不烧模型 Token； Rust 内核驱动，轻快强悍，可视化接入 Grok、Tavily、Exa、TinyFish、Firecrawl，五源无缝兜底。.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_lain_in_coding_dsh_grok_search_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def lain_in_coding_dsh_grok_search_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def lain_in_coding_dsh_grok_search_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def lain_in_coding_dsh_grok_search_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def lain_in_coding_dsh_grok_search_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_lain_in_coding_dsh_grok_search_available",
    "lain_in_coding_dsh_grok_search_get_info",
    "lain_in_coding_dsh_grok_search_memory_add",
    "lain_in_coding_dsh_grok_search_memory_search",
    "lain_in_coding_dsh_grok_search_run",
]
