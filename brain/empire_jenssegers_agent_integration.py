"""Agent Parser integration for OKTIMAS (2743/550) — http-client.

Upstream : https://github.com/jenssegers/agent
License  : MIT
Tier     : native-offline
Ops      : demo | test_plan | request_plan | curl_build | response_audit

What OKTIMAS does with it: PHP desktop and mobile user agent parser with Laravel support.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2743, 'slug': 'jenssegers/agent', 'name': 'Agent Parser', 'license': 'MIT', 'domain': 'http-client', 'summary': 'PHP desktop and mobile user agent parser with Laravel support.', 'extra_ops': ['test_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_jenssegers_agent_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def jenssegers_agent_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def jenssegers_agent_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def jenssegers_agent_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def jenssegers_agent_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_jenssegers_agent_available",
    "jenssegers_agent_get_info",
    "jenssegers_agent_memory_add",
    "jenssegers_agent_memory_search",
    "jenssegers_agent_run",
]
