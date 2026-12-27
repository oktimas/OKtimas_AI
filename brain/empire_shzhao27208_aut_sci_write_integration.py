"""Aut Sci Write integration for OKTIMAS (10184/550) — prompt-optimization.

Upstream : https://github.com/ShZhao27208/Aut_Sci_Write
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: Academic research skills suite for AI Agent — literature search/download (WoS+Elsevier+Springer), PDF extraction, figure cropping, review writing, Zotero sync, and PPT/Html generation.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 10184, 'slug': 'ShZhao27208/Aut_Sci_Write', 'name': 'Aut Sci Write', 'license': 'AGPL-3.0', 'domain': 'prompt-optimization', 'summary': 'Academic research skills suite for AI Agent — literature search/download (WoS+Elsevier+Springer), PDF extraction, figure cropping, review writing, Zotero sync, and PPT/Html generation.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GNU Affero General Public License v3.0'}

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


def is_shzhao27208_aut_sci_write_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def shzhao27208_aut_sci_write_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def shzhao27208_aut_sci_write_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def shzhao27208_aut_sci_write_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def shzhao27208_aut_sci_write_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_shzhao27208_aut_sci_write_available",
    "shzhao27208_aut_sci_write_get_info",
    "shzhao27208_aut_sci_write_memory_add",
    "shzhao27208_aut_sci_write_memory_search",
    "shzhao27208_aut_sci_write_run",
]
