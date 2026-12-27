"""Openzeppelin Skills integration for OKTIMAS (5917/550) — prompt-optimization.

Upstream : https://github.com/OpenZeppelin/openzeppelin-skills
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: Agent skills for secure smart contract development with OpenZeppelin Contracts libraries.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5917, 'slug': 'OpenZeppelin/openzeppelin-skills', 'name': 'Openzeppelin Skills', 'license': 'AGPL-3.0', 'domain': 'prompt-optimization', 'summary': 'Agent skills for secure smart contract development with OpenZeppelin Contracts libraries.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GNU Affero General Public License v3.0'}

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


def is_openzeppelin_openzeppelin_skills_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def openzeppelin_openzeppelin_skills_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def openzeppelin_openzeppelin_skills_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def openzeppelin_openzeppelin_skills_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def openzeppelin_openzeppelin_skills_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_openzeppelin_openzeppelin_skills_available",
    "openzeppelin_openzeppelin_skills_get_info",
    "openzeppelin_openzeppelin_skills_memory_add",
    "openzeppelin_openzeppelin_skills_memory_search",
    "openzeppelin_openzeppelin_skills_run",
]
