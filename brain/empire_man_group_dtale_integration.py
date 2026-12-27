"""D-Tale integration for OKTIMAS (1141/550) — data-profiling.

Upstream : https://github.com/man-group/dtale
License  : LGPL-2.1
Tier     : native-offline
Ops      : demo | eda_report | outlier_scan | profile_table

What OKTIMAS does with it: Interactive dataframe exploration in the browser (D-Tale).

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1141, 'slug': 'man-group/dtale', 'name': 'D-Tale', 'license': 'LGPL-2.1', 'domain': 'data-profiling', 'summary': 'Interactive dataframe exploration in the browser (D-Tale).', 'extra_ops': ['eda_report', 'outlier_scan'], 'link_status': 'unchecked', 'license_verified': True, 'license_detail': 'LGPL-2.1 (read from LICENSE)'}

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


def is_man_group_dtale_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def man_group_dtale_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def man_group_dtale_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def man_group_dtale_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def man_group_dtale_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_man_group_dtale_available",
    "man_group_dtale_get_info",
    "man_group_dtale_memory_add",
    "man_group_dtale_memory_search",
    "man_group_dtale_run",
]
