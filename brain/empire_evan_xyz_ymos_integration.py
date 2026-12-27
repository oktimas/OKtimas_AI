"""YMOS integration for OKTIMAS (5659/550) — agent-architecture.

Upstream : https://github.com/Evan-XYZ/YMOS
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: Agent时代一个支持自我进化的投资操作系统：帮你盯市场做投研，把你的策略沉淀成规则、把你的操盘变成流程、把你的决策留成证据，用真实结果反过来迭代自己。少犯错，活得久。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5659, 'slug': 'Evan-XYZ/YMOS', 'name': 'YMOS', 'license': 'NOASSERTION', 'domain': 'agent-architecture', 'summary': 'Agent时代一个支持自我进化的投资操作系统：帮你盯市场做投研，把你的策略沉淀成规则、把你的操盘变成流程、把你的决策留成证据，用真实结果反过来迭代自己。少犯错，活得久。.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_evan_xyz_ymos_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def evan_xyz_ymos_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def evan_xyz_ymos_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def evan_xyz_ymos_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def evan_xyz_ymos_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_evan_xyz_ymos_available",
    "evan_xyz_ymos_get_info",
    "evan_xyz_ymos_memory_add",
    "evan_xyz_ymos_memory_search",
    "evan_xyz_ymos_run",
]
