"""RuiC Pixel Explainer integration for OKTIMAS (4817/550) — prompt-optimization.

Upstream : https://github.com/HRuiCcc/RuiC-pixel-explainer
License  : unverified
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: 像素游戏化讲解片生成产线（Agent Skill）：给一段口播文案，产出 1920×1080/30fps 的像素 RPG 讲解短片。角色分两条路线——有生图用参考图生成 4×4 透明动作表与半身表情，没生图直接代码绘制半身＋Q 版小人；章节轨 + 单行字幕 + 语义组件，逐帧导出、逐帧可复现.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4817, 'slug': 'HRuiCcc/RuiC-pixel-explainer', 'name': 'RuiC Pixel Explainer', 'license': 'unverified', 'domain': 'prompt-optimization', 'summary': '像素游戏化讲解片生成产线（Agent Skill）：给一段口播文案，产出 1920×1080/30fps 的像素 RPG 讲解短片。角色分两条路线——有生图用参考图生成 4×4 透明动作表与半身表情，没生图直接代码绘制半身＋Q 版小人；章节轨 + 单行字幕 + 语义组件，逐帧导出、逐帧可复现.', 'link_status': 'ok', 'license_verified': False, 'license_detail': ''}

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


def is_hruiccc_ruic_pixel_explainer_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def hruiccc_ruic_pixel_explainer_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def hruiccc_ruic_pixel_explainer_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def hruiccc_ruic_pixel_explainer_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def hruiccc_ruic_pixel_explainer_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_hruiccc_ruic_pixel_explainer_available",
    "hruiccc_ruic_pixel_explainer_get_info",
    "hruiccc_ruic_pixel_explainer_memory_add",
    "hruiccc_ruic_pixel_explainer_memory_search",
    "hruiccc_ruic_pixel_explainer_run",
]
