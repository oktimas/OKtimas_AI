"""Siyuan Plugin Copilot integration for OKTIMAS (6571/550) — agent-architecture.

Upstream : https://github.com/Achuan-2/siyuan-plugin-copilot
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: 思源笔记AI Copilot插件，支持基于思源笔记进行AI问答和编辑，支持agent模式调用工具.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6571, 'slug': 'Achuan-2/siyuan-plugin-copilot', 'name': 'Siyuan Plugin Copilot', 'license': 'GPL-3.0', 'domain': 'agent-architecture', 'summary': '思源笔记AI Copilot插件，支持基于思源笔记进行AI问答和编辑，支持agent模式调用工具.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GNU General Public License v3.0'}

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


def is_achuan_2_siyuan_plugin_copilot_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def achuan_2_siyuan_plugin_copilot_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def achuan_2_siyuan_plugin_copilot_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def achuan_2_siyuan_plugin_copilot_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def achuan_2_siyuan_plugin_copilot_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_achuan_2_siyuan_plugin_copilot_available",
    "achuan_2_siyuan_plugin_copilot_get_info",
    "achuan_2_siyuan_plugin_copilot_memory_add",
    "achuan_2_siyuan_plugin_copilot_memory_search",
    "achuan_2_siyuan_plugin_copilot_run",
]
