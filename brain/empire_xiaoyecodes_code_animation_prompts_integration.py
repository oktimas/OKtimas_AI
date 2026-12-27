"""Code Animation Prompts integration for OKTIMAS (186 · XiaoyeCodes/code-animation-prompts) — agent-skills.

Upstream : https://github.com/XiaoyeCodes/code-animation-prompts
License  : NOASSERTION (unverified — see license_detail)
Tier     : native-offline
Ops      : demo | skill_plan | skill_manifest_check | skill_token_budget | skill_matrix

What OKTIMAS does with it: 341 种代码动画风格提示词、196 张参考静帧与离线挑选器，封装为 Claude Code / Codex Skill，支持一键导入与 HTML 视频渲染。 — agent-skill manifest checks, trigger planning and context budget.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'XiaoyeCodes/code-animation-prompts', 'name': 'Code Animation Prompts', 'license': 'NOASSERTION', 'domain': 'agent-skills', 'summary': '341 种代码动画风格提示词、196 张参考静帧与离线挑选器，封装为 Claude Code / Codex Skill，支持一键导入与 HTML 视频渲染。 — agent-skill manifest checks, trigger planning and context budget.', 'extra_ops': [], 'license_verified': False, 'license_detail': '# 来源、许可与免费分享约定', 'link_status': 'ok', 'user_num': 186, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/XiaoyeCodes/code-animation-prompts', 'stars': 2136, 'language': 'HTML', 'size_kb': 125376, 'default_branch': 'main', 'pushed_at': '2026-11-05T07:56:11Z', 'archived': False, 'w2': True, 'num': 10519}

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


def is_xiaoyecodes_code_animation_prompts_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def xiaoyecodes_code_animation_prompts_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def xiaoyecodes_code_animation_prompts_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def xiaoyecodes_code_animation_prompts_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def xiaoyecodes_code_animation_prompts_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_xiaoyecodes_code_animation_prompts_available", "xiaoyecodes_code_animation_prompts_get_info",
    "xiaoyecodes_code_animation_prompts_memory_add", "xiaoyecodes_code_animation_prompts_memory_search", "xiaoyecodes_code_animation_prompts_run",
]
