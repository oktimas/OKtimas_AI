"""Dsh Capability Menu integration for OKTIMAS (6769/550) — prompt-optimization.

Upstream : https://github.com/PKUfudawei/dsh-capability-menu
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: 管理 DeepSeek Harness 中工具与技能的暴露策略，支持按需检索与调用。Manage tool and skill exposure in DeepSeek Harness with on-demand discovery and invocation.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6769, 'slug': 'PKUfudawei/dsh-capability-menu', 'name': 'Dsh Capability Menu', 'license': 'Apache-2.0', 'domain': 'prompt-optimization', 'summary': '管理 DeepSeek Harness 中工具与技能的暴露策略，支持按需检索与调用。Manage tool and skill exposure in DeepSeek Harness with on-demand discovery and invocation.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_pkufudawei_dsh_capability_menu_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def pkufudawei_dsh_capability_menu_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def pkufudawei_dsh_capability_menu_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def pkufudawei_dsh_capability_menu_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def pkufudawei_dsh_capability_menu_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_pkufudawei_dsh_capability_menu_available",
    "pkufudawei_dsh_capability_menu_get_info",
    "pkufudawei_dsh_capability_menu_memory_add",
    "pkufudawei_dsh_capability_menu_memory_search",
    "pkufudawei_dsh_capability_menu_run",
]
