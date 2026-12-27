"""Zenfeed integration for OKTIMAS (486 · glidea/zenfeed) — feed-monitor.

Upstream : https://github.com/glidea/zenfeed
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | feed_parse | watch_plan | page_diff | archive_plan

What OKTIMAS does with it: Make RSS great again with AI !! 数据打标请联系 glidea123 (数万并发随时狂飙) — planning, validation and estimation over the public contract.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'glidea/zenfeed', 'name': 'Zenfeed', 'license': 'AGPL-3.0', 'domain': 'feed-monitor', 'summary': 'Make RSS great again with AI !! 数据打标请联系 glidea123 (数万并发随时狂飙) — planning, validation and estimation over the public contract.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'GNU Affero General Public License v3.0', 'link_status': 'ok', 'user_num': 486, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/glidea/zenfeed', 'stars': 1722, 'language': 'Go', 'size_kb': 12953, 'default_branch': 'main', 'pushed_at': '2026-12-14T07:39:23Z', 'archived': False, 'w2': True, 'num': 10807}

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


def is_glidea_zenfeed_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def glidea_zenfeed_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def glidea_zenfeed_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def glidea_zenfeed_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def glidea_zenfeed_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_glidea_zenfeed_available", "glidea_zenfeed_get_info",
    "glidea_zenfeed_memory_add", "glidea_zenfeed_memory_search", "glidea_zenfeed_run",
]
