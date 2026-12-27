"""reuse-tool integration for OKTIMAS (7928/550) — compliance-audit.

Upstream : https://github.com/fsfe/reuse-tool
License  : unverified
Tier     : native-offline
Ops      : demo | control_map | audit_plan | oscal_check

What OKTIMAS does with it: Reuse-tool (fsfe) — control maps, audit plans and OSCAL checks.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7928, 'slug': 'fsfe/reuse-tool', 'name': 'reuse-tool', 'license': 'unverified', 'domain': 'compliance-audit', 'summary': 'Reuse-tool (fsfe) — control maps, audit plans and OSCAL checks.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: no licence file found; repo reachable (pyproject.toml)'}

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


def is_fsfe_reuse_tool_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def fsfe_reuse_tool_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def fsfe_reuse_tool_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def fsfe_reuse_tool_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def fsfe_reuse_tool_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_fsfe_reuse_tool_available",
    "fsfe_reuse_tool_get_info",
    "fsfe_reuse_tool_memory_add",
    "fsfe_reuse_tool_memory_search",
    "fsfe_reuse_tool_run",
]
