"""Openclaw Docs integration for OKTIMAS (4037/550) — agent-architecture.

Upstream : https://github.com/yeuxuan/openclaw-docs
License  : unverified
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: OpenClaw 中文文档站：767 篇安装教程与源码剖析.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4037, 'slug': 'yeuxuan/openclaw-docs', 'name': 'Openclaw Docs', 'license': 'unverified', 'domain': 'agent-architecture', 'summary': 'OpenClaw 中文文档站：767 篇安装教程与源码剖析.', 'link_status': 'ok', 'license_verified': False, 'license_detail': ''}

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


def is_yeuxuan_openclaw_docs_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def yeuxuan_openclaw_docs_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def yeuxuan_openclaw_docs_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def yeuxuan_openclaw_docs_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def yeuxuan_openclaw_docs_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_yeuxuan_openclaw_docs_available",
    "yeuxuan_openclaw_docs_get_info",
    "yeuxuan_openclaw_docs_memory_add",
    "yeuxuan_openclaw_docs_memory_search",
    "yeuxuan_openclaw_docs_run",
]
