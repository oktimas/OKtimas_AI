"""Brain In The Fish integration for OKTIMAS (5963/550) — benchmark.

Upstream : https://github.com/fabio-rovai/brain-in-the-fish
License  : MIT
Tier     : native-offline
Ops      : demo | grade | report | needle | normalize

What OKTIMAS does with it: Score any document. Prove every claim.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5963, 'slug': 'fabio-rovai/brain-in-the-fish', 'name': 'Brain In The Fish', 'license': 'MIT', 'domain': 'benchmark', 'summary': 'Score any document. Prove every claim.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_fabio_rovai_brain_in_the_fish_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def fabio_rovai_brain_in_the_fish_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def fabio_rovai_brain_in_the_fish_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def fabio_rovai_brain_in_the_fish_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def fabio_rovai_brain_in_the_fish_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_fabio_rovai_brain_in_the_fish_available",
    "fabio_rovai_brain_in_the_fish_get_info",
    "fabio_rovai_brain_in_the_fish_memory_add",
    "fabio_rovai_brain_in_the_fish_memory_search",
    "fabio_rovai_brain_in_the_fish_run",
]
