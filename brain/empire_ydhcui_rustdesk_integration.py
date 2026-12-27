"""Rustdesk integration for OKTIMAS (6017/550) — agent-architecture.

Upstream : https://github.com/YDHCUI/rustdesk
License  : unverified
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: 基于rustdesk修改的远程桌面软件，将agent部分分离出来.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6017, 'slug': 'YDHCUI/rustdesk', 'name': 'Rustdesk', 'license': 'unverified', 'domain': 'agent-architecture', 'summary': '基于rustdesk修改的远程桌面软件，将agent部分分离出来.', 'link_status': 'ok', 'license_verified': False, 'license_detail': ''}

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


def is_ydhcui_rustdesk_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def ydhcui_rustdesk_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def ydhcui_rustdesk_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def ydhcui_rustdesk_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def ydhcui_rustdesk_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_ydhcui_rustdesk_available",
    "ydhcui_rustdesk_get_info",
    "ydhcui_rustdesk_memory_add",
    "ydhcui_rustdesk_memory_search",
    "ydhcui_rustdesk_run",
]
