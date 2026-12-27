"""MifBlender integration for OKTIMAS (11283/550) — rl-environment.

Upstream : https://github.com/mifsopo1/MifBlender
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | episode_stats | compare | rollout

What OKTIMAS does with it: Free Blender MCP server and add-on: 741 typed tools for AI-assisted 3D modeling, sculpting, rigging, animation and rendering in a running Blender 3.6-5.3. Works with Claude, Codex, Cursor and other MCP clients. Tested on Windows; macOS…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 11283, 'slug': 'mifsopo1/MifBlender', 'name': 'MifBlender', 'license': 'NOASSERTION', 'domain': 'rl-environment', 'summary': 'Free Blender MCP server and add-on: 741 typed tools for AI-assisted 3D modeling, sculpting, rigging, animation and rendering in a running Blender 3.6-5.3. Works with Claude, Codex, Cursor and other MCP clients. Tested on Windows; macOS…', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_mifsopo1_mifblender_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def mifsopo1_mifblender_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def mifsopo1_mifblender_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def mifsopo1_mifblender_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def mifsopo1_mifblender_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_mifsopo1_mifblender_available",
    "mifsopo1_mifblender_get_info",
    "mifsopo1_mifblender_memory_add",
    "mifsopo1_mifblender_memory_search",
    "mifsopo1_mifblender_run",
]
