"""merlin integration for OKTIMAS (3477/550) — robotics-middleware.

Upstream : https://github.com/Ne0nd0g/merlin
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | ros_graph_plan | qos_profile | tf_tree_check | launch_plan

What OKTIMAS does with it: Merlin is a cross-platform post-exploitation HTTP/2 Command & Control  server and agent written in golang.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3477, 'slug': 'Ne0nd0g/merlin', 'name': 'merlin', 'license': 'GPL-3.0', 'domain': 'robotics-middleware', 'summary': 'Merlin is a cross-platform post-exploitation HTTP/2 Command & Control  server and agent written in golang.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GPL-3.0 (read from LICENSE)'}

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


def is_ne0nd0g_merlin_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def ne0nd0g_merlin_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def ne0nd0g_merlin_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def ne0nd0g_merlin_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def ne0nd0g_merlin_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_ne0nd0g_merlin_available",
    "ne0nd0g_merlin_get_info",
    "ne0nd0g_merlin_memory_add",
    "ne0nd0g_merlin_memory_search",
    "ne0nd0g_merlin_run",
]
