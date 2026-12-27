"""Aut Sci Ppt integration for OKTIMAS (4967/550) — prompt-optimization.

Upstream : https://github.com/ShZhao27208/Aut_Sci_ppt
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: Aut_Sci_PPt is an automated agent designed to convert academic papers (PDF) or structured text into professional, presentation-ready PowerPoint files (.pptx). It is specifically optimized for graduate defense, academic seminars, and…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4967, 'slug': 'ShZhao27208/Aut_Sci_ppt', 'name': 'Aut Sci Ppt', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': 'Aut_Sci_PPt is an automated agent designed to convert academic papers (PDF) or structured text into professional, presentation-ready PowerPoint files (.pptx). It is specifically optimized for graduate defense, academic seminars, and…', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_shzhao27208_aut_sci_ppt_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def shzhao27208_aut_sci_ppt_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def shzhao27208_aut_sci_ppt_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def shzhao27208_aut_sci_ppt_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def shzhao27208_aut_sci_ppt_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_shzhao27208_aut_sci_ppt_available",
    "shzhao27208_aut_sci_ppt_get_info",
    "shzhao27208_aut_sci_ppt_memory_add",
    "shzhao27208_aut_sci_ppt_memory_search",
    "shzhao27208_aut_sci_ppt_run",
]
