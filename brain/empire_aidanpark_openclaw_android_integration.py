"""Openclaw Android integration for OKTIMAS (387 · aidanpark/openclaw-android) — mobile-framework.

Upstream : https://github.com/aidanpark/openclaw-android
License  : MIT
Tier     : native-offline
Ops      : demo | mobileapp_plan | platform_check | mobileapp_budget

What OKTIMAS does with it: Run OpenClaw on Android with a single command — no proot, no Linux — mobile app plans, platform checks and budgets.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'aidanpark/openclaw-android', 'name': 'Openclaw Android', 'license': 'MIT', 'domain': 'mobile-framework', 'summary': 'Run OpenClaw on Android with a single command — no proot, no Linux — mobile app plans, platform checks and budgets.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 387, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/aidanpark/openclaw-android', 'stars': 1834, 'language': 'Kotlin', 'size_kb': 13595, 'default_branch': 'main', 'pushed_at': '2026-10-14T10:29:39Z', 'archived': False, 'w2': True, 'num': 10711}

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


def is_aidanpark_openclaw_android_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def aidanpark_openclaw_android_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def aidanpark_openclaw_android_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def aidanpark_openclaw_android_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def aidanpark_openclaw_android_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_aidanpark_openclaw_android_available", "aidanpark_openclaw_android_get_info",
    "aidanpark_openclaw_android_memory_add", "aidanpark_openclaw_android_memory_search", "aidanpark_openclaw_android_run",
]
