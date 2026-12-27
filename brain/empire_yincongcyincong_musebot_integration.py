"""MuseBot integration for OKTIMAS (371 · yincongcyincong/MuseBot) — messaging.

Upstream : https://github.com/yincongcyincong/MuseBot
License  : MIT
Tier     : native-offline
Ops      : demo | topology_plan | delivery_plan

What OKTIMAS does with it: Agent for Telegram, Discord, Slack, Lark（飞书），dingding（钉钉）, 企业微信, QQ, 微信（wechat） — topology plans and delivery plans.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'yincongcyincong/MuseBot', 'name': 'MuseBot', 'license': 'MIT', 'domain': 'messaging', 'summary': 'Agent for Telegram, Discord, Slack, Lark（飞书），dingding（钉钉）, 企业微信, QQ, 微信（wechat） — topology plans and delivery plans.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 371, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/yincongcyincong/MuseBot', 'stars': 1882, 'language': 'Go', 'size_kb': 7226, 'default_branch': 'main', 'pushed_at': '2026-12-16T02:17:40Z', 'archived': False, 'w2': True, 'num': 10696}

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


def is_yincongcyincong_musebot_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def yincongcyincong_musebot_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def yincongcyincong_musebot_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def yincongcyincong_musebot_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def yincongcyincong_musebot_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_yincongcyincong_musebot_available", "yincongcyincong_musebot_get_info",
    "yincongcyincong_musebot_memory_add", "yincongcyincong_musebot_memory_search", "yincongcyincong_musebot_run",
]
