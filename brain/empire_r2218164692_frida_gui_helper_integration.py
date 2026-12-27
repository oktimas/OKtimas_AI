"""Frida GUI Helper integration for OKTIMAS (6271/550) — benchmark.

Upstream : https://github.com/2218164692/Frida-GUI-Helper
License  : MIT
Tier     : native-offline
Ops      : demo | grade | report | needle | normalize

What OKTIMAS does with it: Lightweight Tauri 2 + Rust + Vue 3 Frida workbench (~2.7 MB) for Android, jailbroken iOS, Remote/Token & Gadget, with a built-in 32-tool MCP Server. 轻量 Frida 桌面工作台，支持安卓 / 越狱 iOS / 远程鉴权 / Gadget 模式，内置 32 工具 MCP 服务与 AI Agent 协同注入、加固探测与…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6271, 'slug': '2218164692/Frida-GUI-Helper', 'name': 'Frida GUI Helper', 'license': 'MIT', 'domain': 'benchmark', 'summary': 'Lightweight Tauri 2 + Rust + Vue 3 Frida workbench (~2.7 MB) for Android, jailbroken iOS, Remote/Token & Gadget, with a built-in 32-tool MCP Server. 轻量 Frida 桌面工作台，支持安卓 / 越狱 iOS / 远程鉴权 / Gadget 模式，内置 32 工具 MCP 服务与 AI Agent 协同注入、加固探测与…', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_r2218164692_frida_gui_helper_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def r2218164692_frida_gui_helper_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def r2218164692_frida_gui_helper_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def r2218164692_frida_gui_helper_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def r2218164692_frida_gui_helper_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_r2218164692_frida_gui_helper_available",
    "r2218164692_frida_gui_helper_get_info",
    "r2218164692_frida_gui_helper_memory_add",
    "r2218164692_frida_gui_helper_memory_search",
    "r2218164692_frida_gui_helper_run",
]
