"""SingleFile integration for OKTIMAS (873/550) — feed-monitor.

Upstream : https://github.com/gildas-lormeau/SingleFile
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | archive_plan | html_clean | feed_parse | watch_plan | page_diff

What OKTIMAS does with it: SingleFile: save a complete page as one portable HTML file.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 873, 'slug': 'gildas-lormeau/SingleFile', 'name': 'SingleFile', 'license': 'AGPL-3.0', 'domain': 'feed-monitor', 'summary': 'SingleFile: save a complete page as one portable HTML file.', 'extra_ops': ['archive_plan', 'html_clean'], 'link_status': 'unchecked', 'license_verified': True, 'license_detail': 'AGPL-3.0 (read from LICENSE)'}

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


def is_gildas_lormeau_singlefile_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def gildas_lormeau_singlefile_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def gildas_lormeau_singlefile_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def gildas_lormeau_singlefile_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def gildas_lormeau_singlefile_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_gildas_lormeau_singlefile_available",
    "gildas_lormeau_singlefile_get_info",
    "gildas_lormeau_singlefile_memory_add",
    "gildas_lormeau_singlefile_memory_search",
    "gildas_lormeau_singlefile_run",
]
