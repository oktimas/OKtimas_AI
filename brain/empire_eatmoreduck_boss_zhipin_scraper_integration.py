"""Boss Zhipin Scraper integration for OKTIMAS (355 · eatmoreduck/boss-zhipin-scraper) — web-extract.

Upstream : https://github.com/eatmoreduck/boss-zhipin-scraper
License  : MIT
Tier     : native-offline
Ops      : demo | extract_text | extract_links | page_metadata | html_clean

What OKTIMAS does with it: Boss直聘爬虫 / BOSS直聘职位数据抓取工具，基于 Chrome CDP 协议复用真实登录态，绕过字体反爬，输出明文薪资 JSON/CSV + 薪资技能分析。A Chrome-CDP-based BOSS Zhipin job scraper/crawler. — page text/link extraction and metadata checks.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'eatmoreduck/boss-zhipin-scraper', 'name': 'Boss Zhipin Scraper', 'license': 'MIT', 'domain': 'web-extract', 'summary': 'Boss直聘爬虫 / BOSS直聘职位数据抓取工具，基于 Chrome CDP 协议复用真实登录态，绕过字体反爬，输出明文薪资 JSON/CSV + 薪资技能分析。A Chrome-CDP-based BOSS Zhipin job scraper/crawler. — page text/link extraction and metadata checks.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 355, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/eatmoreduck/boss-zhipin-scraper', 'stars': 1895, 'language': 'Python', 'size_kb': 2332, 'default_branch': 'master', 'pushed_at': '2026-12-01T08:27:12Z', 'archived': False, 'w2': True, 'num': 10680}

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
    "stars": SPEC.get("stars", 0),
    "language": SPEC.get("language", ""),
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_eatmoreduck_boss_zhipin_scraper_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def eatmoreduck_boss_zhipin_scraper_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def eatmoreduck_boss_zhipin_scraper_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def eatmoreduck_boss_zhipin_scraper_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def eatmoreduck_boss_zhipin_scraper_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_eatmoreduck_boss_zhipin_scraper_available", "eatmoreduck_boss_zhipin_scraper_get_info",
    "eatmoreduck_boss_zhipin_scraper_memory_add", "eatmoreduck_boss_zhipin_scraper_memory_search", "eatmoreduck_boss_zhipin_scraper_run",
]
