"""New Term Radar integration for OKTIMAS (42 · zhuyansen/new-term-radar) — feed-monitor.

Upstream : https://github.com/zhuyansen/new-term-radar
License  : MIT
Tier     : native-offline
Ops      : demo | feed_parse | watch_plan | page_diff | archive_plan

What OKTIMAS does with it: Daily radar for new AI terms: names of new models, products and repos, caught on X, Hugging Face, GitHub and sitemaps before keyword tools list them. — planning, validation and estimation over the public contract.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'zhuyansen/new-term-radar', 'name': 'New Term Radar', 'license': 'MIT', 'domain': 'feed-monitor', 'summary': 'Daily radar for new AI terms: names of new models, products and repos, caught on X, Hugging Face, GitHub and sitemaps before keyword tools list them. — planning, validation and estimation over the public contract.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 42, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/zhuyansen/new-term-radar', 'stars': 2297, 'language': 'Python', 'size_kb': 6646, 'default_branch': 'main', 'pushed_at': '2026-12-14T07:05:05Z', 'archived': False, 'w2': True, 'num': 10388}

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


def is_zhuyansen_new_term_radar_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def zhuyansen_new_term_radar_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def zhuyansen_new_term_radar_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def zhuyansen_new_term_radar_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def zhuyansen_new_term_radar_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_zhuyansen_new_term_radar_available", "zhuyansen_new_term_radar_get_info",
    "zhuyansen_new_term_radar_memory_add", "zhuyansen_new_term_radar_memory_search", "zhuyansen_new_term_radar_run",
]
