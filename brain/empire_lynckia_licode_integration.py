"""licode integration for OKTIMAS (3707/550) — rtc-media.

Upstream : https://github.com/lynckia/licode
License  : MIT
Tier     : native-offline
Ops      : demo | rtc_plan | sfu_budget | rtc_codec_matrix

What OKTIMAS does with it: Licode (lynckia) — realtime media topology plans, SFU capacity budgets and codec matrices.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3707, 'slug': 'lynckia/licode', 'name': 'licode', 'license': 'MIT', 'domain': 'rtc-media', 'summary': 'Licode (lynckia) — realtime media topology plans, SFU capacity budgets and codec matrices.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_lynckia_licode_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def lynckia_licode_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def lynckia_licode_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def lynckia_licode_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def lynckia_licode_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_lynckia_licode_available",
    "lynckia_licode_get_info",
    "lynckia_licode_memory_add",
    "lynckia_licode_memory_search",
    "lynckia_licode_run",
]
