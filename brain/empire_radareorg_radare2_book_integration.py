"""radare2-book integration for OKTIMAS (6815/550) — malware-analysis.

Upstream : https://github.com/radareorg/radare2-book
License  : unverified
Tier     : native-offline
Ops      : demo | malware_plan | sample_check | malware_budget

What OKTIMAS does with it: radare2-book (radareorg) — triage plan, sample/hash check and sandbox budget.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6815, 'slug': 'radareorg/radare2-book', 'name': 'radare2-book', 'license': 'unverified', 'domain': 'malware-analysis', 'summary': 'radare2-book (radareorg) — triage plan, sample/hash check and sandbox budget.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_radareorg_radare2_book_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def radareorg_radare2_book_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def radareorg_radare2_book_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def radareorg_radare2_book_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def radareorg_radare2_book_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_radareorg_radare2_book_available",
    "radareorg_radare2_book_get_info",
    "radareorg_radare2_book_memory_add",
    "radareorg_radare2_book_memory_search",
    "radareorg_radare2_book_run",
]
