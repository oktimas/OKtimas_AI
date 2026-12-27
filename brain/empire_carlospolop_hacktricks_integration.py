"""hacktricks integration for OKTIMAS (4390/550) — security-wordlists.

Upstream : https://github.com/carlospolop/hacktricks
License  : unverified
Tier     : native-offline
Ops      : demo | wordlist_plan | payload_check | wordlist_budget

What OKTIMAS does with it: hacktricks (carlospolop) — wordlist selection plans, payload checks and size budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4390, 'slug': 'carlospolop/hacktricks', 'name': 'hacktricks', 'license': 'unverified', 'domain': 'security-wordlists', 'summary': 'hacktricks (carlospolop) — wordlist selection plans, payload checks and size budgets.', 'link_status': 'redirect', 'canonical_url': 'https://github.com/HackTricks-wiki/hacktricks', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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
"canonical_url": SPEC["canonical_url"],}


def is_carlospolop_hacktricks_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def carlospolop_hacktricks_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def carlospolop_hacktricks_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def carlospolop_hacktricks_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def carlospolop_hacktricks_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_carlospolop_hacktricks_available",
    "carlospolop_hacktricks_get_info",
    "carlospolop_hacktricks_memory_add",
    "carlospolop_hacktricks_memory_search",
    "carlospolop_hacktricks_run",
]
