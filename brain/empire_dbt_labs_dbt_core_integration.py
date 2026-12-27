"""dbt-core integration for OKTIMAS (491) — data-platform.

Upstream : https://github.com/dbt-labs/dbt-core
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | partition_plan | compaction_plan | table_design | query_cost

What OKTIMAS does with it: dbt-core - data transformation framework: OKTIMAS gets modeling, config review and scoring with memory.

House implementation only.  The op algorithms are written from the upstream
README / paper / public API contract in the shared impl modules; no upstream
source is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 675, 'slug': 'dbt-labs/dbt-core', 'name': 'dbt-core', 'license': 'Apache-2.0', 'domain': 'data-platform', 'summary': 'dbt-core - data transformation framework: OKTIMAS gets modeling, config review and scoring with memory.', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)', 'license_source': 'file', 'display_num': 491, 'url': 'https://github.com/dbt-labs/dbt-core'}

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


def is_dbt_labs_dbt_core_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def dbt_labs_dbt_core_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def dbt_labs_dbt_core_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def dbt_labs_dbt_core_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def dbt_labs_dbt_core_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_dbt_labs_dbt_core_available",
    "dbt_labs_dbt_core_get_info",
    "dbt_labs_dbt_core_memory_add",
    "dbt_labs_dbt_core_memory_search",
    "dbt_labs_dbt_core_run",
]
