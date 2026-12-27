"""Hack-with-Github/Awesome-Hacking integration for OKTIMAS (8825/550) — security-docs.

Upstream : https://github.com/Hack-with-Github/Awesome-Hacking
License  : CC0-1.0
Tier     : native-offline
Ops      : demo | docs_index_plan | docs_coverage_check | docs_citation_matrix

What OKTIMAS does with it: Awesome-Hacking (Hack-with-Github) — knowledge-base index plans, coverage checks and citation matrices.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8825, 'slug': 'Hack-with-Github/Awesome-Hacking', 'name': 'Hack-with-Github/Awesome-Hacking', 'license': 'CC0-1.0', 'domain': 'security-docs', 'summary': 'Awesome-Hacking (Hack-with-Github) — knowledge-base index plans, coverage checks and citation matrices.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'CC0-1.0 (read from LICENSE)'}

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


def is_hack_with_github_awesome_hacking_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def hack_with_github_awesome_hacking_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def hack_with_github_awesome_hacking_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def hack_with_github_awesome_hacking_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def hack_with_github_awesome_hacking_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_hack_with_github_awesome_hacking_available",
    "hack_with_github_awesome_hacking_get_info",
    "hack_with_github_awesome_hacking_memory_add",
    "hack_with_github_awesome_hacking_memory_search",
    "hack_with_github_awesome_hacking_run",
]
