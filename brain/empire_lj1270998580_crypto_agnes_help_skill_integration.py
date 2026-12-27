"""Agnes Help Skill integration for OKTIMAS (10981/550) — prompt-optimization.

Upstream : https://github.com/lj1270998580-crypto/Agnes-help-skill
License  : unverified
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: Agnes AI 全模态 API 非官方帮助中心：完整 API 文档 + 通用支持 Skill。已同步 Agnes 3.0 Flash（512K 上下文 / 65,536 输出 / 三端点 / Thinking）与 Image 2.5 Flash，覆盖文本、图像、视频模型接入，适配 Claude Code、Codex、OpenClaw、Hermes、WorkBuddy 等工具，所有信息基于最新官方文档。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 10981, 'slug': 'lj1270998580-crypto/Agnes-help-skill', 'name': 'Agnes Help Skill', 'license': 'unverified', 'domain': 'prompt-optimization', 'summary': 'Agnes AI 全模态 API 非官方帮助中心：完整 API 文档 + 通用支持 Skill。已同步 Agnes 3.0 Flash（512K 上下文 / 65,536 输出 / 三端点 / Thinking）与 Image 2.5 Flash，覆盖文本、图像、视频模型接入，适配 Claude Code、Codex、OpenClaw、Hermes、WorkBuddy 等工具，所有信息基于最新官方文档。.', 'link_status': 'ok', 'license_verified': False, 'license_detail': ''}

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


def is_lj1270998580_crypto_agnes_help_skill_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def lj1270998580_crypto_agnes_help_skill_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def lj1270998580_crypto_agnes_help_skill_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def lj1270998580_crypto_agnes_help_skill_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def lj1270998580_crypto_agnes_help_skill_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_lj1270998580_crypto_agnes_help_skill_available",
    "lj1270998580_crypto_agnes_help_skill_get_info",
    "lj1270998580_crypto_agnes_help_skill_memory_add",
    "lj1270998580_crypto_agnes_help_skill_memory_search",
    "lj1270998580_crypto_agnes_help_skill_run",
]
