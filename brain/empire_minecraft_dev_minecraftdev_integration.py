"""MinecraftDev integration for OKTIMAS (384 · minecraft-dev/MinecraftDev) — editor-ide.

Upstream : https://github.com/minecraft-dev/MinecraftDev
License  : LGPL-3.0
Tier     : native-offline
Ops      : demo | editor_plan | editor_plugin_check | editor_budget

What OKTIMAS does with it: Plugin for IntelliJ IDEA that gives special support for Minecraft modding projects. — editor plans, plugin checks and budgets.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'minecraft-dev/MinecraftDev', 'name': 'MinecraftDev', 'license': 'LGPL-3.0', 'domain': 'editor-ide', 'summary': 'Plugin for IntelliJ IDEA that gives special support for Minecraft modding projects. — editor plans, plugin checks and budgets.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'GNU Lesser General Public License v3.0', 'link_status': 'ok', 'user_num': 384, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/minecraft-dev/MinecraftDev', 'stars': 1836, 'language': 'Kotlin', 'size_kb': 18630, 'default_branch': 'dev', 'pushed_at': '2026-12-10T21:17:11Z', 'archived': False, 'w2': True, 'num': 10708}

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


def is_minecraft_dev_minecraftdev_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def minecraft_dev_minecraftdev_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def minecraft_dev_minecraftdev_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def minecraft_dev_minecraftdev_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def minecraft_dev_minecraftdev_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_minecraft_dev_minecraftdev_available", "minecraft_dev_minecraftdev_get_info",
    "minecraft_dev_minecraftdev_memory_add", "minecraft_dev_minecraftdev_memory_search", "minecraft_dev_minecraftdev_run",
]
