"""MCP Chinese Getting Started Guide integration for OKTIMAS (3052/550) — learning-corpus.

Upstream : https://github.com/liaokongVFX/MCP-Chinese-Getting-Started-Guide
License  : unverified
Tier     : native-offline
Ops      : demo | study_plan | curriculum_map | corpus_audit | exercise_plan

What OKTIMAS does with it: Chinese quick-start guide for Model Context Protocol programming.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3052, 'slug': 'liaokongVFX/MCP-Chinese-Getting-Started-Guide', 'name': 'MCP Chinese Getting Started Guide', 'license': 'unverified', 'domain': 'learning-corpus', 'summary': 'Chinese quick-start guide for Model Context Protocol programming.', 'extra_ops': ['study_plan'], 'link_status': 'ok', 'license_verified': False, 'license_detail': ''}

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


def is_liaokongvfx_mcp_chinese_getting_started_guide_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def liaokongvfx_mcp_chinese_getting_started_guide_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def liaokongvfx_mcp_chinese_getting_started_guide_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def liaokongvfx_mcp_chinese_getting_started_guide_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def liaokongvfx_mcp_chinese_getting_started_guide_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_liaokongvfx_mcp_chinese_getting_started_guide_available",
    "liaokongvfx_mcp_chinese_getting_started_guide_get_info",
    "liaokongvfx_mcp_chinese_getting_started_guide_memory_add",
    "liaokongvfx_mcp_chinese_getting_started_guide_memory_search",
    "liaokongvfx_mcp_chinese_getting_started_guide_run",
]
