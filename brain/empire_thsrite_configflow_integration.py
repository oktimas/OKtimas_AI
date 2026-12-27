"""Configflow integration for OKTIMAS (6761/550) — agent-architecture.

Upstream : https://github.com/thsrite/configflow
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: 一个 Web 工具，支持在 Web 界面配置订阅、节点、规则等，可生成对应的 Mihomo (Clash Meta) 、Surge、MosDNS 配置文件。同时支持 Agent 远程管理，可将配置自动推送到多台服务器。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6761, 'slug': 'thsrite/configflow', 'name': 'Configflow', 'license': 'MIT', 'domain': 'agent-architecture', 'summary': '一个 Web 工具，支持在 Web 界面配置订阅、节点、规则等，可生成对应的 Mihomo (Clash Meta) 、Surge、MosDNS 配置文件。同时支持 Agent 远程管理，可将配置自动推送到多台服务器。.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_thsrite_configflow_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def thsrite_configflow_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def thsrite_configflow_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def thsrite_configflow_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def thsrite_configflow_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_thsrite_configflow_available",
    "thsrite_configflow_get_info",
    "thsrite_configflow_memory_add",
    "thsrite_configflow_memory_search",
    "thsrite_configflow_run",
]
