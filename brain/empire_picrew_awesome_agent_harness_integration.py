"""Awesome Agent Harness integration for OKTIMAS (217 · Picrew/awesome-agent-harness) — catalog-registry.

Upstream : https://github.com/Picrew/awesome-agent-harness
License  : unverified (unverified — see license_detail)
Tier     : native-offline
Ops      : demo | catalog_search | catalog_entry | catalog_audit

What OKTIMAS does with it: An awesome list of Agent Harness engineering resources, including GitHub projects, tools, benchmarks, and practical guides. — catalog search, entry lookup and corpus audit.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'Picrew/awesome-agent-harness', 'name': 'Awesome Agent Harness', 'license': 'unverified', 'domain': 'catalog-registry', 'summary': 'An awesome list of Agent Harness engineering resources, including GitHub projects, tools, benchmarks, and practical guides. — catalog search, entry lookup and corpus audit.', 'extra_ops': [], 'license_verified': False, 'license_detail': 'no licence metadata and no LICENSE file', 'link_status': 'unknown', 'user_num': 217, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/Picrew/awesome-agent-harness', 'stars': 2045, 'language': 'Python', 'size_kb': 506, 'default_branch': 'main', 'pushed_at': '2026-11-04T16:13:23Z', 'archived': False, 'w2': True, 'num': 10549}

SLUG = SPEC["slug"]
SLUG_ID = _er.slug_of(SPEC)
INFO = {
    "name": SPEC["name"],
    "slug": SLUG,
    "url": SPEC.get("url", ""),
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
    "stars": SPEC.get("stars", 0),
    "language": SPEC.get("language", ""),
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_picrew_awesome_agent_harness_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def picrew_awesome_agent_harness_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def picrew_awesome_agent_harness_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def picrew_awesome_agent_harness_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def picrew_awesome_agent_harness_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_picrew_awesome_agent_harness_available", "picrew_awesome_agent_harness_get_info",
    "picrew_awesome_agent_harness_memory_add", "picrew_awesome_agent_harness_memory_search", "picrew_awesome_agent_harness_run",
]
