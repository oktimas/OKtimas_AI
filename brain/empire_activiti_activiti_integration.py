"""Activiti integration for OKTIMAS (1174/550) — workflow-orchestration.

Upstream : https://github.com/Activiti/Activiti
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | durable_exec_plan | orchestration_check | saga_plan | signal_wait_plan

What OKTIMAS does with it: Lightweight BPMN process engine for embedding workflows in Java applications.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1174, 'slug': 'Activiti/Activiti', 'name': 'Activiti', 'license': 'Apache-2.0', 'domain': 'workflow-orchestration', 'summary': 'Lightweight BPMN process engine for embedding workflows in Java applications.', 'extra_ops': ['durable_exec_plan', 'orchestration_check'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE.txt)'}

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


def is_activiti_activiti_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def activiti_activiti_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def activiti_activiti_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def activiti_activiti_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def activiti_activiti_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_activiti_activiti_available",
    "activiti_activiti_get_info",
    "activiti_activiti_memory_add",
    "activiti_activiti_memory_search",
    "activiti_activiti_run",
]
