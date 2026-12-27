"""Svg Diagram integration for OKTIMAS (3742/550) — prompt-optimization.

Upstream : https://github.com/bybit-exchange/svg-diagram
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: Agent skill that draws architecture, flowchart, sequence, data-flow and lifecycle diagrams as hand-placed SVG, to one linted house style.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3742, 'slug': 'bybit-exchange/svg-diagram', 'name': 'Svg Diagram', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': 'Agent skill that draws architecture, flowchart, sequence, data-flow and lifecycle diagrams as hand-placed SVG, to one linted house style.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_bybit_exchange_svg_diagram_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def bybit_exchange_svg_diagram_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def bybit_exchange_svg_diagram_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def bybit_exchange_svg_diagram_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def bybit_exchange_svg_diagram_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_bybit_exchange_svg_diagram_available",
    "bybit_exchange_svg_diagram_get_info",
    "bybit_exchange_svg_diagram_memory_add",
    "bybit_exchange_svg_diagram_memory_search",
    "bybit_exchange_svg_diagram_run",
]
