"""Hatchet integration for OKTIMAS (1177/550) — workflow-orchestration.

Upstream : https://github.com/hatchet-dev/hatchet
License  : MIT
Tier     : native-offline
Ops      : demo | durable_exec_plan | orchestration_check | saga_plan | signal_wait_plan

What OKTIMAS does with it: Task queue and workflow engine built on Postgres with durable execution, retries and concurrency limits.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1177, 'slug': 'hatchet-dev/hatchet', 'name': 'Hatchet', 'license': 'MIT', 'domain': 'workflow-orchestration', 'summary': 'Task queue and workflow engine built on Postgres with durable execution, retries and concurrency limits.', 'extra_ops': ['durable_exec_plan', 'orchestration_check'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'matched signature phrases: permission is hereby granted, free of charge, without restriction'}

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


def is_hatchet_dev_hatchet_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def hatchet_dev_hatchet_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def hatchet_dev_hatchet_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def hatchet_dev_hatchet_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def hatchet_dev_hatchet_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_hatchet_dev_hatchet_available",
    "hatchet_dev_hatchet_get_info",
    "hatchet_dev_hatchet_memory_add",
    "hatchet_dev_hatchet_memory_search",
    "hatchet_dev_hatchet_run",
]
