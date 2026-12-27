"""WeChat Selkies integration for OKTIMAS (2714/550) — desktop-app.

Upstream : https://github.com/nickrunning/wechat-selkies
License  : MIT
Tier     : native-offline
Ops      : demo | action_plan | desktop_plan | bundle_plan | sign_plan | runtime_budget

What OKTIMAS does with it: Linux web-based WeChat/QQ with AI agent skills, local Chinese input and multi-arch support.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2714, 'slug': 'nickrunning/wechat-selkies', 'name': 'WeChat Selkies', 'license': 'MIT', 'domain': 'desktop-app', 'summary': 'Linux web-based WeChat/QQ with AI agent skills, local Chinese input and multi-arch support.', 'extra_ops': ['action_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_nickrunning_wechat_selkies_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def nickrunning_wechat_selkies_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def nickrunning_wechat_selkies_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def nickrunning_wechat_selkies_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def nickrunning_wechat_selkies_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_nickrunning_wechat_selkies_available",
    "nickrunning_wechat_selkies_get_info",
    "nickrunning_wechat_selkies_memory_add",
    "nickrunning_wechat_selkies_memory_search",
    "nickrunning_wechat_selkies_run",
]
