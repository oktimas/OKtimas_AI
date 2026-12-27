"""notion_news integration for OKTIMAS (92/309) — mcp-server.

Upstream : https://github.com/notionhq/notion_news
License  : unverified (unverified — see license_detail)
Tier     : native-offline
Ops      : demo | mcp_tool_surface | mcp_risk_review | mcp_args_plan

What OKTIMAS does with it: Notion_news (notionhq) — MCP server scoping, tool catalogue and transport planning.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine module; no upstream source is
copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'notionhq/notion_news', 'name': 'notion_news', 'license': 'unverified', 'domain': 'mcp-server', 'summary': 'Notion_news (notionhq) — MCP server scoping, tool catalogue and transport planning.', 'extra_ops': [], 'license_verified': False, 'license_detail': 'no licence metadata and no LICENSE file', 'link_status': 'unknown', 'user_num': 92, 'list_id': '650b', 'source': 'user list 650b (2026-12-10)', 'flag': '', 'num': 5079, 'url': 'https://github.com/notionhq/notion_news'}

SLUG = SPEC["slug"]
SLUG_ID = _er.slug_of(SPEC)
INFO = {
    "name": SPEC["name"],
    "slug": SLUG,
    "url": SPEC.get("url", ""),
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
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_notionhq_notion_news_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def notionhq_notion_news_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def notionhq_notion_news_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def notionhq_notion_news_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def notionhq_notion_news_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_notionhq_notion_news_available", "notionhq_notion_news_get_info",
    "notionhq_notion_news_memory_add", "notionhq_notion_news_memory_search", "notionhq_notion_news_run",
]
