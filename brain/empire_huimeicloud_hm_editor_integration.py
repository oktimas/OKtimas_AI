"""Hm Editor integration for OKTIMAS (4669/550) — agent-architecture.

Upstream : https://github.com/huimeicloud/hm_editor
License  : LGPL-2.1
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: 一款轻量级、可扩展的、跨平台的、专为医疗信息化设计的电子病历编辑器内核，为EMR（电子病历系统）提供专业的结构化病历编辑与AI接入解决方案。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4669, 'slug': 'huimeicloud/hm_editor', 'name': 'Hm Editor', 'license': 'LGPL-2.1', 'domain': 'agent-architecture', 'summary': '一款轻量级、可扩展的、跨平台的、专为医疗信息化设计的电子病历编辑器内核，为EMR（电子病历系统）提供专业的结构化病历编辑与AI接入解决方案。.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GNU Lesser General Public License v2.1'}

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


def is_huimeicloud_hm_editor_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def huimeicloud_hm_editor_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def huimeicloud_hm_editor_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def huimeicloud_hm_editor_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def huimeicloud_hm_editor_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_huimeicloud_hm_editor_available",
    "huimeicloud_hm_editor_get_info",
    "huimeicloud_hm_editor_memory_add",
    "huimeicloud_hm_editor_memory_search",
    "huimeicloud_hm_editor_run",
]
