"""scholarly integration for OKTIMAS (2144/550) — scholarly-publishing.

Upstream : https://github.com/scholarly-python-package/scholarly
License  : Unlicense
Tier     : native-offline
Ops      : demo | doi_normalize | citation_parse | metadata_check

What OKTIMAS does with it: Retrieves author and citation data from Google Scholar.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2144, 'slug': 'scholarly-python-package/scholarly', 'name': 'scholarly', 'license': 'Unlicense', 'domain': 'scholarly-publishing', 'summary': 'Retrieves author and citation data from Google Scholar.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Unlicense (read from LICENSE.txt)'}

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


def is_scholarly_python_package_scholarly_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def scholarly_python_package_scholarly_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def scholarly_python_package_scholarly_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def scholarly_python_package_scholarly_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def scholarly_python_package_scholarly_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_scholarly_python_package_scholarly_available",
    "scholarly_python_package_scholarly_get_info",
    "scholarly_python_package_scholarly_memory_add",
    "scholarly_python_package_scholarly_memory_search",
    "scholarly_python_package_scholarly_run",
]
