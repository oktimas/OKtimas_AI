"""dvc integration for OKTIMAS (678) — data-platform.

Upstream : https://github.com/iterative/dvc
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | partition_plan | compaction_plan | table_design | query_cost

What OKTIMAS does with it: DVC - Data Version Control: OKTIMAS gets versioning, config review and scoring with memory.

House implementation only.  The op algorithms are written from the upstream
README / paper / public API contract in the shared impl modules; no upstream
source is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 678, 'slug': 'iterative/dvc', 'name': 'dvc', 'license': 'Apache-2.0', 'domain': 'data-platform', 'summary': 'DVC - Data Version Control: OKTIMAS gets versioning, config review and scoring with memory.', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)', 'license_source': 'file', 'url': 'https://github.com/iterative/dvc'}

SLUG = SPEC["slug"]
SLUG_ID = _er.slug_of(SPEC)
INFO = {
    "name": SPEC["name"],
    "slug": SLUG,
    "url": SPEC.get("url", ""),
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
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_iterative_dvc_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def iterative_dvc_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def iterative_dvc_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def iterative_dvc_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def iterative_dvc_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_iterative_dvc_available",
    "iterative_dvc_get_info",
    "iterative_dvc_memory_add",
    "iterative_dvc_memory_search",
    "iterative_dvc_run",
]
