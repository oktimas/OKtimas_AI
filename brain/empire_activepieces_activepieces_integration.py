"""Activepieces integration for OKTIMAS (1184/550) — workflow-orchestration.

Upstream : https://github.com/activepieces/activepieces
License  : MIT
Tier     : native-offline
Ops      : demo | orchestration_check | signal_wait_plan | durable_exec_plan | saga_plan

What OKTIMAS does with it: Open-source automation builder: trigger/action flows with a large connector catalogue.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1184, 'slug': 'activepieces/activepieces', 'name': 'Activepieces', 'license': 'MIT', 'domain': 'workflow-orchestration', 'summary': 'Open-source automation builder: trigger/action flows with a large connector catalogue.', 'extra_ops': ['orchestration_check', 'signal_wait_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'matched signature phrases: permission is hereby granted, free of charge, without restriction'}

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


def is_activepieces_activepieces_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def activepieces_activepieces_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def activepieces_activepieces_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def activepieces_activepieces_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def activepieces_activepieces_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_activepieces_activepieces_available",
    "activepieces_activepieces_get_info",
    "activepieces_activepieces_memory_add",
    "activepieces_activepieces_memory_search",
    "activepieces_activepieces_run",
]
