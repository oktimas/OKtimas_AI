"""docusaurus-search-local integration for OKTIMAS (6835/550) — docs-tooling.

Upstream : https://github.com/easyops-cn/docusaurus-search-local
License  : MIT
Tier     : native-offline
Ops      : demo | docs_plan | docs_check | docs_site_matrix

What OKTIMAS does with it: docusaurus-search-local (easyops-cn) — docs site plan, link/build check and page matrix.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6835, 'slug': 'easyops-cn/docusaurus-search-local', 'name': 'docusaurus-search-local', 'license': 'MIT', 'domain': 'docs-tooling', 'summary': 'docusaurus-search-local (easyops-cn) — docs site plan, link/build check and page matrix.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_easyops_cn_docusaurus_search_local_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def easyops_cn_docusaurus_search_local_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def easyops_cn_docusaurus_search_local_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def easyops_cn_docusaurus_search_local_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def easyops_cn_docusaurus_search_local_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_easyops_cn_docusaurus_search_local_available",
    "easyops_cn_docusaurus_search_local_get_info",
    "easyops_cn_docusaurus_search_local_memory_add",
    "easyops_cn_docusaurus_search_local_memory_search",
    "easyops_cn_docusaurus_search_local_run",
]
