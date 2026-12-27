"""Mediary Scout integration for OKTIMAS (182 · fancydirty/mediary-scout) — self-hosting.

Upstream : https://github.com/fancydirty/mediary-scout
License  : 0BSD
Tier     : native-offline
Ops      : demo | deploy_plan | service_catalog | rollback_plan

What OKTIMAS does with it: 巡影 · 开源 AI 影视自动追更与多网盘媒体库整理工具 / Open-source AI agent for cloud drive media tracking & NAS (夸克 Quark / UC / 115 / 123 / 光鸭 Guangya / 天翼 Tianyi) — deploy plans, service catalogs and rollback plans.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'fancydirty/mediary-scout', 'name': 'Mediary Scout', 'license': '0BSD', 'domain': 'self-hosting', 'summary': '巡影 · 开源 AI 影视自动追更与多网盘媒体库整理工具 / Open-source AI agent for cloud drive media tracking & NAS (夸克 Quark / UC / 115 / 123 / 光鸭 Guangya / 天翼 Tianyi) — deploy plans, service catalogs and rollback plans.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'BSD Zero Clause License', 'link_status': 'ok', 'user_num': 182, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/fancydirty/mediary-scout', 'stars': 2119, 'language': 'TypeScript', 'size_kb': 22560, 'default_branch': 'main', 'pushed_at': '2026-12-18T15:00:06Z', 'archived': False, 'w2': True, 'num': 10515}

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


def is_fancydirty_mediary_scout_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def fancydirty_mediary_scout_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def fancydirty_mediary_scout_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def fancydirty_mediary_scout_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def fancydirty_mediary_scout_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_fancydirty_mediary_scout_available", "fancydirty_mediary_scout_get_info",
    "fancydirty_mediary_scout_memory_add", "fancydirty_mediary_scout_memory_search", "fancydirty_mediary_scout_run",
]
