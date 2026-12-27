"""Mckinsey Style Visualization Skill integration for OKTIMAS (6774/550) — prompt-optimization.

Upstream : https://github.com/kgraph57/mckinsey-style-visualization-skill
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: Agent Skill that turns messy notes into rendered strategy-consulting visuals, with SVG examples and validation.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6774, 'slug': 'kgraph57/mckinsey-style-visualization-skill', 'name': 'Mckinsey Style Visualization Skill', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': 'Agent Skill that turns messy notes into rendered strategy-consulting visuals, with SVG examples and validation.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_kgraph57_mckinsey_style_visualization_skill_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def kgraph57_mckinsey_style_visualization_skill_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def kgraph57_mckinsey_style_visualization_skill_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def kgraph57_mckinsey_style_visualization_skill_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def kgraph57_mckinsey_style_visualization_skill_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_kgraph57_mckinsey_style_visualization_skill_available",
    "kgraph57_mckinsey_style_visualization_skill_get_info",
    "kgraph57_mckinsey_style_visualization_skill_memory_add",
    "kgraph57_mckinsey_style_visualization_skill_memory_search",
    "kgraph57_mckinsey_style_visualization_skill_run",
]
