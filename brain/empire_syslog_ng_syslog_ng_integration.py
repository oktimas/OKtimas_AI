"""syslog-ng/syslog-ng integration for OKTIMAS (9174/550) — siem.

Upstream : https://github.com/syslog-ng/syslog-ng
License  : BSD-3-Clause
Tier     : native-offline
Ops      : demo | siem_source_plan | siem_parse_check | siem_ingest_budget | siem_retention_matrix

What OKTIMAS does with it: syslog-ng (syslog-ng) — log-source plans, parse checks and ingest/retention budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9174, 'slug': 'syslog-ng/syslog-ng', 'name': 'syslog-ng/syslog-ng', 'license': 'BSD-3-Clause', 'domain': 'siem', 'summary': 'syslog-ng (syslog-ng) — log-source plans, parse checks and ingest/retention budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'BSD-3-Clause (read from COPYING)'}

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


def is_syslog_ng_syslog_ng_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def syslog_ng_syslog_ng_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def syslog_ng_syslog_ng_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def syslog_ng_syslog_ng_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def syslog_ng_syslog_ng_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_syslog_ng_syslog_ng_available",
    "syslog_ng_syslog_ng_get_info",
    "syslog_ng_syslog_ng_memory_add",
    "syslog_ng_syslog_ng_memory_search",
    "syslog_ng_syslog_ng_run",
]
