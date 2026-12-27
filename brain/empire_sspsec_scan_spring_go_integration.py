"""Scan Spring Go integration for OKTIMAS (10355/550) — benchmark.

Upstream : https://github.com/sspsec/Scan-Spring-GO
License  : MIT
Tier     : native-offline
Ops      : demo | grade | report | needle | normalize

What OKTIMAS does with it: Spring Boot & Spring Framework vulnerability scanner (17 modules + MCP server for AI-assisted pentesting) written in Go.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 10355, 'slug': 'sspsec/Scan-Spring-GO', 'name': 'Scan Spring Go', 'license': 'MIT', 'domain': 'benchmark', 'summary': 'Spring Boot & Spring Framework vulnerability scanner (17 modules + MCP server for AI-assisted pentesting) written in Go.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_sspsec_scan_spring_go_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def sspsec_scan_spring_go_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def sspsec_scan_spring_go_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def sspsec_scan_spring_go_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def sspsec_scan_spring_go_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_sspsec_scan_spring_go_available",
    "sspsec_scan_spring_go_get_info",
    "sspsec_scan_spring_go_memory_add",
    "sspsec_scan_spring_go_memory_search",
    "sspsec_scan_spring_go_run",
]
