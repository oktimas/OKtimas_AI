"""zero2Leetcode integration for OKTIMAS (10865/550) — agent-architecture.

Upstream : https://github.com/ranxi2001/zero2Leetcode
License  : unverified
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: 从零基础 Python 到企业笔试机试的系统性LeetCode100刷题指南-配置免费AI刷题助手.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 10865, 'slug': 'ranxi2001/zero2Leetcode', 'name': 'zero2Leetcode', 'license': 'unverified', 'domain': 'agent-architecture', 'summary': '从零基础 Python 到企业笔试机试的系统性LeetCode100刷题指南-配置免费AI刷题助手.', 'link_status': 'ok', 'license_verified': False, 'license_detail': ''}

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


def is_ranxi2001_zero2leetcode_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def ranxi2001_zero2leetcode_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def ranxi2001_zero2leetcode_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def ranxi2001_zero2leetcode_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def ranxi2001_zero2leetcode_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_ranxi2001_zero2leetcode_available",
    "ranxi2001_zero2leetcode_get_info",
    "ranxi2001_zero2leetcode_memory_add",
    "ranxi2001_zero2leetcode_memory_search",
    "ranxi2001_zero2leetcode_run",
]
