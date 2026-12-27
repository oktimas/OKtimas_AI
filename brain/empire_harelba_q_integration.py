"""q integration for OKTIMAS (1560/550) — data-cli.

Upstream : https://github.com/harelba/q
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | query_plan_cli | csv_profile | json_query_plan | table_transform_plan

What OKTIMAS does with it: Runs SQL queries directly on CSV and delimited files.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1560, 'slug': 'harelba/q', 'name': 'q', 'license': 'GPL-3.0', 'domain': 'data-cli', 'summary': 'Runs SQL queries directly on CSV and delimited files.', 'extra_ops': ['query_plan_cli', 'csv_profile'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GPL-3.0 (read from LICENSE)'}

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


def is_harelba_q_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def harelba_q_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def harelba_q_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def harelba_q_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def harelba_q_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_harelba_q_available",
    "harelba_q_get_info",
    "harelba_q_memory_add",
    "harelba_q_memory_search",
    "harelba_q_run",
]
