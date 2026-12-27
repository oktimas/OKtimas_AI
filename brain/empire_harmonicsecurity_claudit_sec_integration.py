"""Claudit Sec integration for OKTIMAS (10287/550) — post-training-rl.

Upstream : https://github.com/HarmonicSecurity/claudit-sec
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | config_review | train_plan | loss | dataset_audit | grpo

What OKTIMAS does with it: Security audit tool for Claude Desktop and Claude Code on macOS — single-command visibility into MCP servers, extensions, plugins, connectors, scheduled tasks, and permissions.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 10287, 'slug': 'HarmonicSecurity/claudit-sec', 'name': 'Claudit Sec', 'license': 'Apache-2.0', 'domain': 'post-training-rl', 'summary': 'Security audit tool for Claude Desktop and Claude Code on macOS — single-command visibility into MCP servers, extensions, plugins, connectors, scheduled tasks, and permissions.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_harmonicsecurity_claudit_sec_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def harmonicsecurity_claudit_sec_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def harmonicsecurity_claudit_sec_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def harmonicsecurity_claudit_sec_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def harmonicsecurity_claudit_sec_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_harmonicsecurity_claudit_sec_available",
    "harmonicsecurity_claudit_sec_get_info",
    "harmonicsecurity_claudit_sec_memory_add",
    "harmonicsecurity_claudit_sec_memory_search",
    "harmonicsecurity_claudit_sec_run",
]
