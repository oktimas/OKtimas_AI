"""rsyslog/rsyslog integration for OKTIMAS (9175/550) — siem.

Upstream : https://github.com/rsyslog/rsyslog
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | siem_source_plan | siem_parse_check | siem_ingest_budget | siem_retention_matrix

What OKTIMAS does with it: rsyslog (rsyslog) — log-source plans, parse checks and ingest/retention budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9175, 'slug': 'rsyslog/rsyslog', 'name': 'rsyslog/rsyslog', 'license': 'GPL-3.0', 'domain': 'siem', 'summary': 'rsyslog (rsyslog) — log-source plans, parse checks and ingest/retention budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GPL-3.0 (read from COPYING)'}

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


def is_rsyslog_rsyslog_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def rsyslog_rsyslog_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def rsyslog_rsyslog_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def rsyslog_rsyslog_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def rsyslog_rsyslog_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_rsyslog_rsyslog_available",
    "rsyslog_rsyslog_get_info",
    "rsyslog_rsyslog_memory_add",
    "rsyslog_rsyslog_memory_search",
    "rsyslog_rsyslog_run",
]
