"""usql integration for OKTIMAS (1566/550) — database-cli.

Upstream : https://github.com/xo/usql
License  : MIT
Tier     : native-offline
Ops      : demo | db_session_plan | query_safety_check

What OKTIMAS does with it: Universal SQL CLI for many database engines.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1566, 'slug': 'xo/usql', 'name': 'usql', 'license': 'MIT', 'domain': 'database-cli', 'summary': 'Universal SQL CLI for many database engines.', 'extra_ops': ['db_session_plan', 'query_safety_check'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_xo_usql_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def xo_usql_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def xo_usql_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def xo_usql_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def xo_usql_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_xo_usql_available",
    "xo_usql_get_info",
    "xo_usql_memory_add",
    "xo_usql_memory_search",
    "xo_usql_run",
]
