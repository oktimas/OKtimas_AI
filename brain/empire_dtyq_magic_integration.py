"""Magic integration for OKTIMAS (2716/550) — workflow-orchestration.

Upstream : https://github.com/dtyq/magic
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | workflow_plan | durable_exec_plan | saga_plan | signal_wait_plan | orchestration_check

What OKTIMAS does with it: All-in-one AI productivity platform: generalist agent + workflow engine + IM + collaborative office.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2716, 'slug': 'dtyq/magic', 'name': 'Magic', 'license': 'NOASSERTION', 'domain': 'workflow-orchestration', 'summary': 'All-in-one AI productivity platform: generalist agent + workflow engine + IM + collaborative office.', 'extra_ops': ['workflow_plan'], 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_dtyq_magic_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def dtyq_magic_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def dtyq_magic_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def dtyq_magic_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def dtyq_magic_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_dtyq_magic_available",
    "dtyq_magic_get_info",
    "dtyq_magic_memory_add",
    "dtyq_magic_memory_search",
    "dtyq_magic_run",
]
