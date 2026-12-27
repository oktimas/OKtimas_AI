"""Miller integration for OKTIMAS (1556/550) — data-cli.

Upstream : https://github.com/johnkerl/miller
License  : BSD-2-Clause
Tier     : native-offline
Ops      : demo | table_transform_plan | csv_profile | query_plan_cli | json_query_plan

What OKTIMAS does with it: CSV/TSV/JSON processing with named-field verbs.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1556, 'slug': 'johnkerl/miller', 'name': 'Miller', 'license': 'BSD-2-Clause', 'domain': 'data-cli', 'summary': 'CSV/TSV/JSON processing with named-field verbs.', 'extra_ops': ['table_transform_plan', 'csv_profile'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'BSD-2-Clause (read from LICENSE.txt)'}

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


def is_johnkerl_miller_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def johnkerl_miller_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def johnkerl_miller_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def johnkerl_miller_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def johnkerl_miller_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_johnkerl_miller_available",
    "johnkerl_miller_get_info",
    "johnkerl_miller_memory_add",
    "johnkerl_miller_memory_search",
    "johnkerl_miller_run",
]
