"""cloc integration for OKTIMAS (787/550) — dependency-graph.

Upstream : https://github.com/AlDanial/cloc
License  : GPL-2.0
Tier     : native-offline
Ops      : demo | loc_stats | dep_graph | cycle_check | unused_dep | dup_code

What OKTIMAS does with it: Counts lines of code by language.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 787, 'slug': 'AlDanial/cloc', 'name': 'cloc', 'license': 'GPL-2.0', 'domain': 'dependency-graph', 'summary': 'Counts lines of code by language.', 'extra_ops': ['loc_stats'], 'link_status': 'unchecked', 'license_verified': True, 'license_detail': 'GPL-2.0 (read from LICENSE)'}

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


def is_aldanial_cloc_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def aldanial_cloc_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def aldanial_cloc_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def aldanial_cloc_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def aldanial_cloc_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_aldanial_cloc_available",
    "aldanial_cloc_get_info",
    "aldanial_cloc_memory_add",
    "aldanial_cloc_memory_search",
    "aldanial_cloc_run",
]
