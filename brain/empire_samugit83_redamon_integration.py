"""Redamon integration for OKTIMAS (3015/550) — web-pentest.

Upstream : https://github.com/samugit83/redamon
License  : MIT
Tier     : native-offline
Ops      : demo | pentest_plan | request_check | pentest_budget

What OKTIMAS does with it: Self-hosted AI penetration testing framework that maps attack surfaces and exploits from a Kali sandbox with approval gates.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3015, 'slug': 'samugit83/redamon', 'name': 'Redamon', 'license': 'MIT', 'domain': 'web-pentest', 'summary': 'Self-hosted AI penetration testing framework that maps attack surfaces and exploits from a Kali sandbox with approval gates.', 'extra_ops': ['pentest_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_samugit83_redamon_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def samugit83_redamon_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def samugit83_redamon_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def samugit83_redamon_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def samugit83_redamon_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_samugit83_redamon_available",
    "samugit83_redamon_get_info",
    "samugit83_redamon_memory_add",
    "samugit83_redamon_memory_search",
    "samugit83_redamon_run",
]
