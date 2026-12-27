"""Web Rooter integration for OKTIMAS (6183/550) — rag-graph.

Upstream : https://github.com/baojiachen0214/web-rooter
License  : MIT
Tier     : native-offline
Ops      : demo | route | rank | chunk | graph_extract

What OKTIMAS does with it: WebRooter | AI Web Crawling Agent：一个专为 AI 设计的网页访问和爬虫系统，让 AI 可以自主访问网页、提取信息、爬取网站。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6183, 'slug': 'baojiachen0214/web-rooter', 'name': 'Web Rooter', 'license': 'MIT', 'domain': 'rag-graph', 'summary': 'WebRooter | AI Web Crawling Agent：一个专为 AI 设计的网页访问和爬虫系统，让 AI 可以自主访问网页、提取信息、爬取网站。.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_baojiachen0214_web_rooter_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def baojiachen0214_web_rooter_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def baojiachen0214_web_rooter_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def baojiachen0214_web_rooter_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def baojiachen0214_web_rooter_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_baojiachen0214_web_rooter_available",
    "baojiachen0214_web_rooter_get_info",
    "baojiachen0214_web_rooter_memory_add",
    "baojiachen0214_web_rooter_memory_search",
    "baojiachen0214_web_rooter_run",
]
