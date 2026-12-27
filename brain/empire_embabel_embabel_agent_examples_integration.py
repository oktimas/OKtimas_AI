"""Embabel Agent Examples integration for OKTIMAS (6375/550) — agent-society.

Upstream : https://github.com/embabel/embabel-agent-examples
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | plan | score | vote | episode_stats

What OKTIMAS does with it: Agent Framework Examples for Java and Kotlin Developers.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6375, 'slug': 'embabel/embabel-agent-examples', 'name': 'Embabel Agent Examples', 'license': 'Apache-2.0', 'domain': 'agent-society', 'summary': 'Agent Framework Examples for Java and Kotlin Developers.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_embabel_embabel_agent_examples_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def embabel_embabel_agent_examples_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def embabel_embabel_agent_examples_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def embabel_embabel_agent_examples_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def embabel_embabel_agent_examples_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_embabel_embabel_agent_examples_available",
    "embabel_embabel_agent_examples_get_info",
    "embabel_embabel_agent_examples_memory_add",
    "embabel_embabel_agent_examples_memory_search",
    "embabel_embabel_agent_examples_run",
]
