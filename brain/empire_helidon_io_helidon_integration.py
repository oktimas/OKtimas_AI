"""helidon integration for OKTIMAS (5460/550) — web-framework.

Upstream : https://github.com/helidon-io/helidon
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | web_plan | route_check | web_budget

What OKTIMAS does with it: Helidon (helidon-io) — framework capability profile, routing/middleware plan and deployment notes.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5460, 'slug': 'helidon-io/helidon', 'name': 'helidon', 'license': 'Apache-2.0', 'domain': 'web-framework', 'summary': 'Helidon (helidon-io) — framework capability profile, routing/middleware plan and deployment notes.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE.txt)'}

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


def is_helidon_io_helidon_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def helidon_io_helidon_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def helidon_io_helidon_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def helidon_io_helidon_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def helidon_io_helidon_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_helidon_io_helidon_available",
    "helidon_io_helidon_get_info",
    "helidon_io_helidon_memory_add",
    "helidon_io_helidon_memory_search",
    "helidon_io_helidon_run",
]
