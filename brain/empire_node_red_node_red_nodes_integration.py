"""node-red-nodes integration for OKTIMAS (6220/550) — workflow-orchestration.

Upstream : https://github.com/node-red/node-red-nodes
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | durable_exec_plan | saga_plan | signal_wait_plan | orchestration_check

What OKTIMAS does with it: node-red-nodes (node-red) — durable execution plan, saga/compensation and signal-wait checks.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6220, 'slug': 'node-red/node-red-nodes', 'name': 'node-red-nodes', 'license': 'Apache-2.0', 'domain': 'workflow-orchestration', 'summary': 'node-red-nodes (node-red) — durable execution plan, saga/compensation and signal-wait checks.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_node_red_node_red_nodes_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def node_red_node_red_nodes_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def node_red_node_red_nodes_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def node_red_node_red_nodes_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def node_red_node_red_nodes_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_node_red_node_red_nodes_available",
    "node_red_node_red_nodes_get_info",
    "node_red_node_red_nodes_memory_add",
    "node_red_node_red_nodes_memory_search",
    "node_red_node_red_nodes_run",
]
