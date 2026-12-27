"""Ladybird integration for OKTIMAS (1954/550) — web-browser.

Upstream : https://github.com/ladybirdbrowser/ladybird
License  : BSD-2-Clause
Tier     : native-offline
Ops      : demo | browser_profile | browser_privacy_check | engine_budget

What OKTIMAS does with it: Independent browser engine with its own web platform.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1954, 'slug': 'ladybirdbrowser/ladybird', 'name': 'Ladybird', 'license': 'BSD-2-Clause', 'domain': 'web-browser', 'summary': 'Independent browser engine with its own web platform.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'BSD-2-Clause (read from LICENSE)'}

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


def is_ladybirdbrowser_ladybird_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def ladybirdbrowser_ladybird_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def ladybirdbrowser_ladybird_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def ladybirdbrowser_ladybird_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def ladybirdbrowser_ladybird_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_ladybirdbrowser_ladybird_available",
    "ladybirdbrowser_ladybird_get_info",
    "ladybirdbrowser_ladybird_memory_add",
    "ladybirdbrowser_ladybird_memory_search",
    "ladybirdbrowser_ladybird_run",
]
