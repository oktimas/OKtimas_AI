"""The Elements Of Style integration for OKTIMAS (3970/550) — agent-architecture.

Upstream : https://github.com/obra/the-elements-of-style
License  : unverified
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: William Strunk Jr.'s Elements of Style (1918) in markdown format for AI agents.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3970, 'slug': 'obra/the-elements-of-style', 'name': 'The Elements Of Style', 'license': 'unverified', 'domain': 'agent-architecture', 'summary': "William Strunk Jr.'s Elements of Style (1918) in markdown format for AI agents.", 'link_status': 'ok', 'license_verified': False, 'license_detail': ''}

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


def is_obra_the_elements_of_style_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def obra_the_elements_of_style_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def obra_the_elements_of_style_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def obra_the_elements_of_style_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def obra_the_elements_of_style_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_obra_the_elements_of_style_available",
    "obra_the_elements_of_style_get_info",
    "obra_the_elements_of_style_memory_add",
    "obra_the_elements_of_style_memory_search",
    "obra_the_elements_of_style_run",
]
