"""joblib integration for OKTIMAS (9297/550) — dataframe.

Upstream : https://github.com/joblib/joblib
License  : BSD-3-Clause
Tier     : native-offline
Ops      : demo | df_plan | dtype_check | df_budget

What OKTIMAS does with it: joblib (joblib) — frame plan, join/partition strategy and memory budget.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9297, 'slug': 'joblib/joblib', 'name': 'joblib', 'license': 'BSD-3-Clause', 'domain': 'dataframe', 'summary': 'joblib (joblib) — frame plan, join/partition strategy and memory budget.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'LICENSE.txt: BSD 3-Clause License'}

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


def is_joblib_joblib_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def joblib_joblib_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def joblib_joblib_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def joblib_joblib_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def joblib_joblib_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_joblib_joblib_available",
    "joblib_joblib_get_info",
    "joblib_joblib_memory_add",
    "joblib_joblib_memory_search",
    "joblib_joblib_run",
]
