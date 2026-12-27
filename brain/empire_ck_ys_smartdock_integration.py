"""SmartDock integration for OKTIMAS (10731/550) — agent-architecture.

Upstream : https://github.com/ck-ys/SmartDock
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: 开源的智能体工作台：会话 / 技能 / 工具 / 自动化 / 沙箱，同一底座带用户画像引擎；Java 21 + Spring Boot 3.5 + Vue 3.5，Apache-2.0，10 分钟本地跑通。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 10731, 'slug': 'ck-ys/SmartDock', 'name': 'SmartDock', 'license': 'Apache-2.0', 'domain': 'agent-architecture', 'summary': '开源的智能体工作台：会话 / 技能 / 工具 / 自动化 / 沙箱，同一底座带用户画像引擎；Java 21 + Spring Boot 3.5 + Vue 3.5，Apache-2.0，10 分钟本地跑通。.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_ck_ys_smartdock_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def ck_ys_smartdock_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def ck_ys_smartdock_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def ck_ys_smartdock_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def ck_ys_smartdock_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_ck_ys_smartdock_available",
    "ck_ys_smartdock_get_info",
    "ck_ys_smartdock_memory_add",
    "ck_ys_smartdock_memory_search",
    "ck_ys_smartdock_run",
]
