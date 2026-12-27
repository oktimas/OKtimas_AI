"""ws integration for OKTIMAS (3377/550) — messaging.

Upstream : https://github.com/websockets/ws
License  : MIT
Tier     : native-offline
Ops      : demo | topology_plan | delivery_plan

What OKTIMAS does with it: Simple to use, blazing fast and thoroughly tested WebSocket client and server for Node.js

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3377, 'slug': 'websockets/ws', 'name': 'ws', 'license': 'MIT', 'domain': 'messaging', 'summary': 'Simple to use, blazing fast and thoroughly tested WebSocket client and server for Node.js', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_websockets_ws_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def websockets_ws_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def websockets_ws_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def websockets_ws_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def websockets_ws_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_websockets_ws_available",
    "websockets_ws_get_info",
    "websockets_ws_memory_add",
    "websockets_ws_memory_search",
    "websockets_ws_run",
]
