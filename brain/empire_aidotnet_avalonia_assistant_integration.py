"""Avalonia Assistant integration for OKTIMAS (4827/550) — agent-architecture.

Upstream : https://github.com/AIDotNet/Avalonia-Assistant
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: Windows 桌面 AI 助理。Agent 循环用 pi.net 的 Pi.CodingAgent， 界面用 TKCode.Arc，交互参考 WorkBuddy：左侧任务与空间， 中间对话，输入框里带模型、权限和工作区选择。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4827, 'slug': 'AIDotNet/Avalonia-Assistant', 'name': 'Avalonia Assistant', 'license': 'MIT', 'domain': 'agent-architecture', 'summary': 'Windows 桌面 AI 助理。Agent 循环用 pi.net 的 Pi.CodingAgent， 界面用 TKCode.Arc，交互参考 WorkBuddy：左侧任务与空间， 中间对话，输入框里带模型、权限和工作区选择。.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_aidotnet_avalonia_assistant_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def aidotnet_avalonia_assistant_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def aidotnet_avalonia_assistant_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def aidotnet_avalonia_assistant_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def aidotnet_avalonia_assistant_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_aidotnet_avalonia_assistant_available",
    "aidotnet_avalonia_assistant_get_info",
    "aidotnet_avalonia_assistant_memory_add",
    "aidotnet_avalonia_assistant_memory_search",
    "aidotnet_avalonia_assistant_run",
]
