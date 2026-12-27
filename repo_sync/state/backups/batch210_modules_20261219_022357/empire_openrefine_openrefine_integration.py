"""OpenRefine integration for OKTIMAS (136/18) — data-profiling.

Upstream : https://github.com/OpenRefine/OpenRefine
License  : BSD-3-Clause [read from the upstream LICENSE file]
Tier     : native-offline
Ops      : demo | profile_table | eda_report | outlier_scan

What OKTIMAS does with it: OpenRefine — data cleaning and wrangling workbench: table profiling, EDA report and outlier scan before any transform is trusted.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engines (brain/empire_engines.py);
no upstream source is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8964, 'slug': 'OpenRefine/OpenRefine', 'name': 'OpenRefine', 'license': 'BSD-3-Clause', 'domain': 'data-profiling', 'summary': 'OpenRefine — data cleaning and wrangling workbench: table profiling, EDA report and outlier scan before any transform is trusted.', 'extra_ops': [], 'link_status': 'ok', 'license_verified': True, 'license_source': 'file', 'license_detail': 'BSD-3-Clause (read from LICENSE.txt)', 'license_evidence': 'https://raw.githubusercontent.com/OpenRefine/OpenRefine/HEAD/LICENSE.txt', 'user_num': 136, 'list_id': '210', 'source': 'user list 210 (2026-12-16)', 'flag': '', 'resolution': 'direct', 'url': 'https://github.com/OpenRefine/OpenRefine'}

SLUG = SPEC["slug"]
SLUG_ID = _er.slug_of(SPEC)
INFO = {
    "name": SPEC["name"],
    "slug": SLUG,
    "url": SPEC.get("url", ""),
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
    "license_source": SPEC.get("license_source", "none"),
    "license_evidence": SPEC.get("license_evidence", ""),
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_openrefine_openrefine_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def openrefine_openrefine_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def openrefine_openrefine_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def openrefine_openrefine_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def openrefine_openrefine_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_openrefine_openrefine_available",
    "openrefine_openrefine_get_info",
    "openrefine_openrefine_memory_add",
    "openrefine_openrefine_memory_search",
    "openrefine_openrefine_run",
]
