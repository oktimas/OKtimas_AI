"""BRLTTY integration for OKTIMAS (2292/550) — civic-tech.

Upstream : https://github.com/brltty/brltty
License  : LGPL-2.1
Tier     : native-offline
Ops      : demo | civic_plan | participation_check | community_budget

What OKTIMAS does with it: Braille display driver and screen reader.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2292, 'slug': 'brltty/brltty', 'name': 'BRLTTY', 'license': 'LGPL-2.1', 'domain': 'civic-tech', 'summary': 'Braille display driver and screen reader.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GNU Lesser General Public License v2.1'}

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


def is_brltty_brltty_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def brltty_brltty_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def brltty_brltty_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def brltty_brltty_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def brltty_brltty_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_brltty_brltty_available",
    "brltty_brltty_get_info",
    "brltty_brltty_memory_add",
    "brltty_brltty_memory_search",
    "brltty_brltty_run",
]
