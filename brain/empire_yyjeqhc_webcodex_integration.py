"""webcodex integration for OKTIMAS (346/463) — agent-harness.

Upstream : https://github.com/yyjeqhc/webcodex
License  : Apache-2.0 (unverified — see license_detail)
Tier     : native-offline
Ops      : demo | context_budget_plan | patch_plan | repo_map | agent_cost_plan

What OKTIMAS does with it: webcodex (yyjeqhc) — agent loop plan, tool/guardrail check and step/token budget.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared impl module; no upstream source is
copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 10105, 'slug': 'yyjeqhc/webcodex', 'name': 'webcodex', 'license': 'Apache-2.0', 'domain': 'agent-harness', 'summary': 'webcodex (yyjeqhc) — agent loop plan, tool/guardrail check and step/token budget.', 'extra_ops': [], 'link_status': 'ok', 'license_verified': False, 'license_source': 'api-metadata', 'license_detail': '', 'user_num': 346, 'list_id': '650n', 'source': 'user list 650n (2026-12-19)', 'flag': '', 'resolution': 'direct', 'url': 'https://github.com/yyjeqhc/webcodex'}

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
    "license_source": SPEC.get("license_source", "none"),
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_yyjeqhc_webcodex_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def yyjeqhc_webcodex_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def yyjeqhc_webcodex_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def yyjeqhc_webcodex_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def yyjeqhc_webcodex_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_yyjeqhc_webcodex_available",
    "yyjeqhc_webcodex_get_info",
    "yyjeqhc_webcodex_memory_add",
    "yyjeqhc_webcodex_memory_search",
    "yyjeqhc_webcodex_run",
]
