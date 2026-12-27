"""Xiaoer Wx Svg integration for OKTIMAS (9996/550) — prompt-optimization.

Upstream : https://github.com/Jane-xiaoer/xiaoer-wx-svg
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: 小耳公众号SVG：让公众号文章自己动起来。纯 SVG 动效长图 Agent Skill（Claude Code / Codex / Cursor），推草稿箱或粘贴台一键复制。By Xiaoer Omia.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9996, 'slug': 'Jane-xiaoer/xiaoer-wx-svg', 'name': 'Xiaoer Wx Svg', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': '小耳公众号SVG：让公众号文章自己动起来。纯 SVG 动效长图 Agent Skill（Claude Code / Codex / Cursor），推草稿箱或粘贴台一键复制。By Xiaoer Omia.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_jane_xiaoer_xiaoer_wx_svg_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def jane_xiaoer_xiaoer_wx_svg_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def jane_xiaoer_xiaoer_wx_svg_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def jane_xiaoer_xiaoer_wx_svg_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def jane_xiaoer_xiaoer_wx_svg_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_jane_xiaoer_xiaoer_wx_svg_available",
    "jane_xiaoer_xiaoer_wx_svg_get_info",
    "jane_xiaoer_xiaoer_wx_svg_memory_add",
    "jane_xiaoer_xiaoer_wx_svg_memory_search",
    "jane_xiaoer_xiaoer_wx_svg_run",
]
