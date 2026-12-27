"""Alphasift integration for OKTIMAS (3962/550) — benchmark.

Upstream : https://github.com/ZhuLinsen/alphasift
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | grade | report | needle | normalize

What OKTIMAS does with it: AI 量化选股与公开验真引擎（A股/美/港/日/韩/台/印 7市场）：YAML多因子、公告排雷、14工具 STDIO MCP 与免费定时运行 | AI stock screener (7 markets): red-flag filter, MCP & live T+N ledger.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3962, 'slug': 'ZhuLinsen/alphasift', 'name': 'Alphasift', 'license': 'Apache-2.0', 'domain': 'benchmark', 'summary': 'AI 量化选股与公开验真引擎（A股/美/港/日/韩/台/印 7市场）：YAML多因子、公告排雷、14工具 STDIO MCP 与免费定时运行 | AI stock screener (7 markets): red-flag filter, MCP & live T+N ledger.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_zhulinsen_alphasift_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def zhulinsen_alphasift_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def zhulinsen_alphasift_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def zhulinsen_alphasift_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def zhulinsen_alphasift_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_zhulinsen_alphasift_available",
    "zhulinsen_alphasift_get_info",
    "zhulinsen_alphasift_memory_add",
    "zhulinsen_alphasift_memory_search",
    "zhulinsen_alphasift_run",
]
