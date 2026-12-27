"""Dulwich integration for OKTIMAS (795/550) — vcs-release.

Upstream : https://github.com/jelmer/dulwich
License  : GPL-2.0
Tier     : native-offline
Ops      : demo | commit_plan | changelog | semver_bump | pr_review | release_plan | history_plan | update_plan

What OKTIMAS does with it: Pure-Python git implementation.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 795, 'slug': 'jelmer/dulwich', 'name': 'Dulwich', 'license': 'GPL-2.0', 'domain': 'vcs-release', 'summary': 'Pure-Python git implementation.', 'extra_ops': ['commit_plan'], 'link_status': 'unchecked', 'license_verified': True, 'license_detail': 'GPL-2.0 (read from COPYING)'}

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


def is_jelmer_dulwich_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def jelmer_dulwich_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def jelmer_dulwich_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def jelmer_dulwich_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def jelmer_dulwich_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_jelmer_dulwich_available",
    "jelmer_dulwich_get_info",
    "jelmer_dulwich_memory_add",
    "jelmer_dulwich_memory_search",
    "jelmer_dulwich_run",
]
