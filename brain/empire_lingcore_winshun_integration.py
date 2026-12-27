"""WinShun integration for OKTIMAS (172 · LingCore/WinShun) — search-engine.

Upstream : https://github.com/LingCore/WinShun
License  : MIT
Tier     : native-offline
Ops      : demo | se_index_plan | se_index_check | se_index_budget | se_query_matrix

What OKTIMAS does with it: Win顺：免费开源的 Windows 快速搜索启动器。双击 Ctrl，拼音秒搜文件、全文搜索 Word/Excel/PDF、剪贴板历史（代替 Win+V）、对话框搜索、任务栏搜索、插件、AI 助手 MCP。Free Windows search launcher: pinyin file search, full-text search, clipboard… — index plans, query matrices and budget checks.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'LingCore/WinShun', 'name': 'WinShun', 'license': 'MIT', 'domain': 'search-engine', 'summary': 'Win顺：免费开源的 Windows 快速搜索启动器。双击 Ctrl，拼音秒搜文件、全文搜索 Word/Excel/PDF、剪贴板历史（代替 Win+V）、对话框搜索、任务栏搜索、插件、AI 助手 MCP。Free Windows search launcher: pinyin file search, full-text search, clipboard… — index plans, query matrices and budget checks.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 172, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/LingCore/WinShun', 'stars': 2273, 'language': 'C++', 'size_kb': 285405, 'default_branch': 'main', 'pushed_at': '2026-12-20T11:39:37Z', 'archived': False, 'w2': True, 'num': 10505}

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


def is_lingcore_winshun_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def lingcore_winshun_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def lingcore_winshun_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def lingcore_winshun_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def lingcore_winshun_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_lingcore_winshun_available", "lingcore_winshun_get_info",
    "lingcore_winshun_memory_add", "lingcore_winshun_memory_search", "lingcore_winshun_run",
]
