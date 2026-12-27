"""Codex Windows Fast Patch Skill integration for OKTIMAS (3533/550) — prompt-optimization.

Upstream : https://github.com/chen0416ccc-cpu/codex-windows-fast-patch-skill
License  : unverified
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: 此skills用于指导智能体在 Windows 上恢复 Codex Desktop 升级后失效的本地补丁和能力开关。（Computer Use，插件，破限，codex强制汉化，fast mode，手机远控，会话消失等问题）支持每次使用前自动将skills更新到最新版。/These skills are designed to guide the agent in restoring local patches and feature toggles that have…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3533, 'slug': 'chen0416ccc-cpu/codex-windows-fast-patch-skill', 'name': 'Codex Windows Fast Patch Skill', 'license': 'unverified', 'domain': 'prompt-optimization', 'summary': '此skills用于指导智能体在 Windows 上恢复 Codex Desktop 升级后失效的本地补丁和能力开关。（Computer Use，插件，破限，codex强制汉化，fast mode，手机远控，会话消失等问题）支持每次使用前自动将skills更新到最新版。/These skills are designed to guide the agent in restoring local patches and feature toggles that have…', 'link_status': 'ok', 'license_verified': False, 'license_detail': ''}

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


def is_chen0416ccc_cpu_codex_windows_fast_patch_skill_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def chen0416ccc_cpu_codex_windows_fast_patch_skill_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def chen0416ccc_cpu_codex_windows_fast_patch_skill_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def chen0416ccc_cpu_codex_windows_fast_patch_skill_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def chen0416ccc_cpu_codex_windows_fast_patch_skill_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_chen0416ccc_cpu_codex_windows_fast_patch_skill_available",
    "chen0416ccc_cpu_codex_windows_fast_patch_skill_get_info",
    "chen0416ccc_cpu_codex_windows_fast_patch_skill_memory_add",
    "chen0416ccc_cpu_codex_windows_fast_patch_skill_memory_search",
    "chen0416ccc_cpu_codex_windows_fast_patch_skill_run",
]
