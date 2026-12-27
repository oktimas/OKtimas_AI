"""openhanako integration for OKTIMAS (9656/550) — terminal-shell.

Upstream : https://github.com/liliMozi/openhanako
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | shell_plan | rc_check | shell_budget

What OKTIMAS does with it: Openhanako (liliMozi) — native planning, validation and estimation over the public contract.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9656, 'slug': 'liliMozi/openhanako', 'name': 'openhanako', 'license': 'Apache-2.0', 'domain': 'terminal-shell', 'summary': 'Openhanako (liliMozi) — native planning, validation and estimation over the public contract.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_lilimozi_openhanako_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def lilimozi_openhanako_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def lilimozi_openhanako_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def lilimozi_openhanako_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def lilimozi_openhanako_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_lilimozi_openhanako_available",
    "lilimozi_openhanako_get_info",
    "lilimozi_openhanako_memory_add",
    "lilimozi_openhanako_memory_search",
    "lilimozi_openhanako_run",
]
