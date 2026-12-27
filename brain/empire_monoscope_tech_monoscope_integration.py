"""Monoscope integration for OKTIMAS (83 · monoscope-tech/monoscope) — observability.

Upstream : https://github.com/monoscope-tech/monoscope
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | check_plan | slo_plan | status_page_plan

What OKTIMAS does with it: Monoscope lets you ingest and explore your logs, traces and metrics. We store these in S3 compatible buckets. Query in natural language via LLMs. — check plans, SLO plans and status-page plans.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'monoscope-tech/monoscope', 'name': 'Monoscope', 'license': 'AGPL-3.0', 'domain': 'observability', 'summary': 'Monoscope lets you ingest and explore your logs, traces and metrics. We store these in S3 compatible buckets. Query in natural language via LLMs. — check plans, SLO plans and status-page plans.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'GNU Affero General Public License v3.0', 'link_status': 'ok', 'user_num': 83, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/monoscope-tech/monoscope', 'stars': 2253, 'language': 'Haskell', 'size_kb': 68902, 'default_branch': 'master', 'pushed_at': '2026-12-20T11:58:16Z', 'archived': False, 'w2': True, 'num': 10426}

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
    "stars": SPEC.get("stars", 0),
    "language": SPEC.get("language", ""),
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_monoscope_tech_monoscope_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def monoscope_tech_monoscope_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def monoscope_tech_monoscope_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def monoscope_tech_monoscope_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def monoscope_tech_monoscope_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_monoscope_tech_monoscope_available", "monoscope_tech_monoscope_get_info",
    "monoscope_tech_monoscope_memory_add", "monoscope_tech_monoscope_memory_search", "monoscope_tech_monoscope_run",
]
