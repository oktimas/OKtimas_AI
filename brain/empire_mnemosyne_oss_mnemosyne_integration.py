"""Mnemosyne integration for OKTIMAS (2987/550) — memory.

Upstream : https://github.com/mnemosyne-oss/mnemosyne
License  : MIT
Tier     : native-offline
Ops      : demo | notes_plan | rank | chunk | temporal | compress

What OKTIMAS does with it: Zero-cloud AI memory that works everywhere, backed by SQLite with one pure-Python dependency.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2987, 'slug': 'mnemosyne-oss/mnemosyne', 'name': 'Mnemosyne', 'license': 'MIT', 'domain': 'memory', 'summary': 'Zero-cloud AI memory that works everywhere, backed by SQLite with one pure-Python dependency.', 'extra_ops': ['notes_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_mnemosyne_oss_mnemosyne_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def mnemosyne_oss_mnemosyne_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def mnemosyne_oss_mnemosyne_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def mnemosyne_oss_mnemosyne_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def mnemosyne_oss_mnemosyne_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_mnemosyne_oss_mnemosyne_available",
    "mnemosyne_oss_mnemosyne_get_info",
    "mnemosyne_oss_mnemosyne_memory_add",
    "mnemosyne_oss_mnemosyne_memory_search",
    "mnemosyne_oss_mnemosyne_run",
]
