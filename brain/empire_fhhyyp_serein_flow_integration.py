"""Serein Flow integration for OKTIMAS (6279/550) — planning.

Upstream : https://github.com/fhhyyp/serein-flow
License  : unverified
Tier     : native-offline
Ops      : demo | plan | score | config_review

What OKTIMAS does with it: 可扩展的节点流编辑器与工作流引擎，内置 MCP，支持 AI 自动生成节点与流程。An extensible node-flow editor and workflow engine with built-in MCP, enabling AI-powered generation of nodes and workflows.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6279, 'slug': 'fhhyyp/serein-flow', 'name': 'Serein Flow', 'license': 'unverified', 'domain': 'planning', 'summary': '可扩展的节点流编辑器与工作流引擎，内置 MCP，支持 AI 自动生成节点与流程。An extensible node-flow editor and workflow engine with built-in MCP, enabling AI-powered generation of nodes and workflows.', 'link_status': 'ok', 'license_verified': False, 'license_detail': ''}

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


def is_fhhyyp_serein_flow_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def fhhyyp_serein_flow_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def fhhyyp_serein_flow_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def fhhyyp_serein_flow_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def fhhyyp_serein_flow_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_fhhyyp_serein_flow_available",
    "fhhyyp_serein_flow_get_info",
    "fhhyyp_serein_flow_memory_add",
    "fhhyyp_serein_flow_memory_search",
    "fhhyyp_serein_flow_run",
]
