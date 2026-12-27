"""Desktop Pet integration for OKTIMAS (10358/550) — world-model.

Upstream : https://github.com/IvenKooLab/desktop-pet
License  : MIT
Tier     : native-offline
Ops      : demo | rollout | mcts | compare

What OKTIMAS does with it: 可米（Comi）是陪你写代码的 3D 绒质桌宠。多个 AI 编码助手（Harness）同时工作时，她会跟踪任务进度，优先提醒你处理待确认的请求。休息时，抛她一下，看看她会落在哪儿！适配计划涵盖 DeepSeek Harness（DSH）、ZCode、Claude Code、Cursor、OpenCode、Google Antigravity、TRAE 国内版、Codex 和豆包工作。支持 macOS 和 Windows，本地运行。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 10358, 'slug': 'IvenKooLab/desktop-pet', 'name': 'Desktop Pet', 'license': 'MIT', 'domain': 'world-model', 'summary': '可米（Comi）是陪你写代码的 3D 绒质桌宠。多个 AI 编码助手（Harness）同时工作时，她会跟踪任务进度，优先提醒你处理待确认的请求。休息时，抛她一下，看看她会落在哪儿！适配计划涵盖 DeepSeek Harness（DSH）、ZCode、Claude Code、Cursor、OpenCode、Google Antigravity、TRAE 国内版、Codex 和豆包工作。支持 macOS 和 Windows，本地运行。.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_ivenkoolab_desktop_pet_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def ivenkoolab_desktop_pet_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def ivenkoolab_desktop_pet_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def ivenkoolab_desktop_pet_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def ivenkoolab_desktop_pet_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_ivenkoolab_desktop_pet_available",
    "ivenkoolab_desktop_pet_get_info",
    "ivenkoolab_desktop_pet_memory_add",
    "ivenkoolab_desktop_pet_memory_search",
    "ivenkoolab_desktop_pet_run",
]
