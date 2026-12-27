"""mcp-scan integration for OKTIMAS (223) — runtime-security.

Upstream : https://github.com/invariantlabs-ai/mcp-scan
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | rule_eval | log_parse | waf_plan

What OKTIMAS does with it: Mcp-scan (invariantlabs-ai) — rule evaluation, log parsing and WAF plans.

House implementation only.  The op algorithms are written from the upstream
README / paper / public API contract in the shared impl modules; no upstream
source is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'invariantlabs-ai/mcp-scan', 'name': 'mcp-scan', 'license': 'Apache-2.0', 'domain': 'runtime-security', 'summary': 'Mcp-scan (invariantlabs-ai) — rule evaluation, log parsing and WAF plans.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'Apache-2.0 (metadata from LICENSE)', 'license_source': 'repo_cards:metadata', 'link_status': 'metadata-only', 'user_num': 223, 'list_id': '1000', 'source': 'user-list-2026-12-16', 'flag': '', 'num': 6813, 'display_num': 223, 'url': 'https://github.com/invariantlabs-ai/mcp-scan'}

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


def is_invariantlabs_ai_mcp_scan_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def invariantlabs_ai_mcp_scan_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def invariantlabs_ai_mcp_scan_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def invariantlabs_ai_mcp_scan_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def invariantlabs_ai_mcp_scan_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_invariantlabs_ai_mcp_scan_available",
    "invariantlabs_ai_mcp_scan_get_info",
    "invariantlabs_ai_mcp_scan_memory_add",
    "invariantlabs_ai_mcp_scan_memory_search",
    "invariantlabs_ai_mcp_scan_run",
]
