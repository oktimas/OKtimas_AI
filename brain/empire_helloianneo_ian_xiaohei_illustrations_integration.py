"""ian-xiaohei-illustrations integration for OKTIMAS (9359/550) — mcp-server.

Upstream : https://github.com/helloianneo/ian-xiaohei-illustrations
License  : MIT
Tier     : native-offline
Ops      : demo | mcp_tool_surface | mcp_risk_review | mcp_args_plan

What OKTIMAS does with it: Ian-xiaohei-illustrations (helloianneo) — MCP server scoping, tool catalogue and transport planning.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9359, 'slug': 'helloianneo/ian-xiaohei-illustrations', 'name': 'ian-xiaohei-illustrations', 'license': 'MIT', 'domain': 'mcp-server', 'summary': 'Ian-xiaohei-illustrations (helloianneo) — MCP server scoping, tool catalogue and transport planning.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_helloianneo_ian_xiaohei_illustrations_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def helloianneo_ian_xiaohei_illustrations_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def helloianneo_ian_xiaohei_illustrations_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def helloianneo_ian_xiaohei_illustrations_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def helloianneo_ian_xiaohei_illustrations_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_helloianneo_ian_xiaohei_illustrations_available",
    "helloianneo_ian_xiaohei_illustrations_get_info",
    "helloianneo_ian_xiaohei_illustrations_memory_add",
    "helloianneo_ian_xiaohei_illustrations_memory_search",
    "helloianneo_ian_xiaohei_illustrations_run",
]
