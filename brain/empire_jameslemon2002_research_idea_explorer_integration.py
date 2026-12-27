"""Research Idea Explorer integration for OKTIMAS (7217/550) — peft-quantization.

Upstream : https://github.com/jameslemon2002/research-idea-explorer
License  : MIT
Tier     : native-offline
Ops      : demo | lora_plan | quant_plan | config_review

What OKTIMAS does with it: Literature-grounded research idea exploration for CLI agents. 文献驱动的研究选题与方向探索工具。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7217, 'slug': 'jameslemon2002/research-idea-explorer', 'name': 'Research Idea Explorer', 'license': 'MIT', 'domain': 'peft-quantization', 'summary': 'Literature-grounded research idea exploration for CLI agents. 文献驱动的研究选题与方向探索工具。.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_jameslemon2002_research_idea_explorer_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def jameslemon2002_research_idea_explorer_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def jameslemon2002_research_idea_explorer_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def jameslemon2002_research_idea_explorer_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def jameslemon2002_research_idea_explorer_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_jameslemon2002_research_idea_explorer_available",
    "jameslemon2002_research_idea_explorer_get_info",
    "jameslemon2002_research_idea_explorer_memory_add",
    "jameslemon2002_research_idea_explorer_memory_search",
    "jameslemon2002_research_idea_explorer_run",
]
