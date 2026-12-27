"""Television integration for OKTIMAS (10211/550) — prompt-optimization.

Upstream : https://github.com/telepath-computer/television
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: The missing GUI for personal agents. Television gives you and your agent a visual space for creating and working with artifacts.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 10211, 'slug': 'telepath-computer/television', 'name': 'Television', 'license': 'NOASSERTION', 'domain': 'prompt-optimization', 'summary': 'The missing GUI for personal agents. Television gives you and your agent a visual space for creating and working with artifacts.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_telepath_computer_television_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def telepath_computer_television_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def telepath_computer_television_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def telepath_computer_television_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def telepath_computer_television_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_telepath_computer_television_available",
    "telepath_computer_television_get_info",
    "telepath_computer_television_memory_add",
    "telepath_computer_television_memory_search",
    "telepath_computer_television_run",
]
