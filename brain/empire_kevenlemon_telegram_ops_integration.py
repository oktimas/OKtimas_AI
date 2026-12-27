"""Telegram Ops integration for OKTIMAS (7087/550) — interpretability.

Upstream : https://github.com/kevenlemon/telegram-ops
License  : MIT
Tier     : native-offline
Ops      : demo | score | compare | compress

What OKTIMAS does with it: 基于 Telethon 编写的 Telegram 关键字监听与全自动营销运维工具。支持多账号登录、网页端(WebUI)管理、自动私信/群回复、智能防封号频率控制及消息归档。Perfect for OSINT, TG marketing, and auto-reply agents.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7087, 'slug': 'kevenlemon/telegram-ops', 'name': 'Telegram Ops', 'license': 'MIT', 'domain': 'interpretability', 'summary': '基于 Telethon 编写的 Telegram 关键字监听与全自动营销运维工具。支持多账号登录、网页端(WebUI)管理、自动私信/群回复、智能防封号频率控制及消息归档。Perfect for OSINT, TG marketing, and auto-reply agents.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_kevenlemon_telegram_ops_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def kevenlemon_telegram_ops_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def kevenlemon_telegram_ops_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def kevenlemon_telegram_ops_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def kevenlemon_telegram_ops_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_kevenlemon_telegram_ops_available",
    "kevenlemon_telegram_ops_get_info",
    "kevenlemon_telegram_ops_memory_add",
    "kevenlemon_telegram_ops_memory_search",
    "kevenlemon_telegram_ops_run",
]
