"""Fail2ban integration for OKTIMAS (909/550) — runtime-security.

Upstream : https://github.com/fail2ban/fail2ban
License  : GPL-2.0
Tier     : native-offline
Ops      : demo | log_parse | waf_plan | rule_eval

What OKTIMAS does with it: Bans hosts after repeated authentication failures.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 909, 'slug': 'fail2ban/fail2ban', 'name': 'Fail2ban', 'license': 'GPL-2.0', 'domain': 'runtime-security', 'summary': 'Bans hosts after repeated authentication failures.', 'extra_ops': ['log_parse', 'waf_plan'], 'link_status': 'unchecked', 'license_verified': True, 'license_detail': 'GPL-2.0 (read from COPYING)'}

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


def is_fail2ban_fail2ban_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def fail2ban_fail2ban_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def fail2ban_fail2ban_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def fail2ban_fail2ban_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def fail2ban_fail2ban_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_fail2ban_fail2ban_available",
    "fail2ban_fail2ban_get_info",
    "fail2ban_fail2ban_memory_add",
    "fail2ban_fail2ban_memory_search",
    "fail2ban_fail2ban_run",
]
