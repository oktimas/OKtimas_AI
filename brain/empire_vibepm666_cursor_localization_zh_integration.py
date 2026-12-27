"""Cursor Localization Zh integration for OKTIMAS (3720/550) — agent-architecture.

Upstream : https://github.com/vibepm666/cursor-localization-zh
License  : unverified
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: 一键将 Grok Build（原 Cursor）IDE 界面深度汉化为简体中文：自动安装 VS Code 语言包，注入词典覆盖设置页、插件市场、SSH 目标等专有界面，并补充少量 Agent 残留英文；支持 Windows / macOS，可一键还原。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3720, 'slug': 'vibepm666/cursor-localization-zh', 'name': 'Cursor Localization Zh', 'license': 'unverified', 'domain': 'agent-architecture', 'summary': '一键将 Grok Build（原 Cursor）IDE 界面深度汉化为简体中文：自动安装 VS Code 语言包，注入词典覆盖设置页、插件市场、SSH 目标等专有界面，并补充少量 Agent 残留英文；支持 Windows / macOS，可一键还原。.', 'link_status': 'ok', 'license_verified': False, 'license_detail': ''}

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


def is_vibepm666_cursor_localization_zh_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def vibepm666_cursor_localization_zh_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def vibepm666_cursor_localization_zh_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def vibepm666_cursor_localization_zh_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def vibepm666_cursor_localization_zh_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_vibepm666_cursor_localization_zh_available",
    "vibepm666_cursor_localization_zh_get_info",
    "vibepm666_cursor_localization_zh_memory_add",
    "vibepm666_cursor_localization_zh_memory_search",
    "vibepm666_cursor_localization_zh_run",
]
