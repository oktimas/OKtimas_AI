"""Paper Figure To Figma integration for OKTIMAS (4665/550) — rag-graph.

Upstream : https://github.com/sidiangongyuan/paper-figure-to-figma
License  : MIT
Tier     : native-offline
Ops      : demo | route | rank | chunk | graph_extract

What OKTIMAS does with it: Agent skill that rebuilds research paper figures as editable Figma vectors — native text, curves and gradients, with SVG/PDF export.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4665, 'slug': 'sidiangongyuan/paper-figure-to-figma', 'name': 'Paper Figure To Figma', 'license': 'MIT', 'domain': 'rag-graph', 'summary': 'Agent skill that rebuilds research paper figures as editable Figma vectors — native text, curves and gradients, with SVG/PDF export.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_sidiangongyuan_paper_figure_to_figma_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def sidiangongyuan_paper_figure_to_figma_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def sidiangongyuan_paper_figure_to_figma_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def sidiangongyuan_paper_figure_to_figma_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def sidiangongyuan_paper_figure_to_figma_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_sidiangongyuan_paper_figure_to_figma_available",
    "sidiangongyuan_paper_figure_to_figma_get_info",
    "sidiangongyuan_paper_figure_to_figma_memory_add",
    "sidiangongyuan_paper_figure_to_figma_memory_search",
    "sidiangongyuan_paper_figure_to_figma_run",
]
