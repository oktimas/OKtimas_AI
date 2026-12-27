"""Taishang Laojun integration for OKTIMAS (3799/550) — prompt-optimization.

Upstream : https://github.com/liuhaisi2026212-maker/taishang-laojun
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: 太上老君·AI炼丹炉：抖音/小红书短视频创作 Skill。不知道拍啥、不会写稿，丢给你的 AI：找对标拆爆款、选题、系列策划、口播稿、标题、复盘、去AI味。Claude Code / Codex 等 npx 一行安装，豆包等聊天智能体用 Bot 版。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3799, 'slug': 'liuhaisi2026212-maker/taishang-laojun', 'name': 'Taishang Laojun', 'license': 'NOASSERTION', 'domain': 'prompt-optimization', 'summary': '太上老君·AI炼丹炉：抖音/小红书短视频创作 Skill。不知道拍啥、不会写稿，丢给你的 AI：找对标拆爆款、选题、系列策划、口播稿、标题、复盘、去AI味。Claude Code / Codex 等 npx 一行安装，豆包等聊天智能体用 Bot 版。.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_liuhaisi2026212_maker_taishang_laojun_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def liuhaisi2026212_maker_taishang_laojun_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def liuhaisi2026212_maker_taishang_laojun_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def liuhaisi2026212_maker_taishang_laojun_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def liuhaisi2026212_maker_taishang_laojun_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_liuhaisi2026212_maker_taishang_laojun_available",
    "liuhaisi2026212_maker_taishang_laojun_get_info",
    "liuhaisi2026212_maker_taishang_laojun_memory_add",
    "liuhaisi2026212_maker_taishang_laojun_memory_search",
    "liuhaisi2026212_maker_taishang_laojun_run",
]
