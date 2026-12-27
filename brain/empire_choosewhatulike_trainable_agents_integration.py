"""Trainable Agents integration for OKTIMAS (3934/550) — data-synthesis.

Upstream : https://github.com/choosewhatulike/trainable-agents
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | dataset_audit | filter | synthesize | dedup

What OKTIMAS does with it: Code and datasets for "Character-LLM: A Trainable Agent for Role-Playing".

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3934, 'slug': 'choosewhatulike/trainable-agents', 'name': 'Trainable Agents', 'license': 'Apache-2.0', 'domain': 'data-synthesis', 'summary': 'Code and datasets for "Character-LLM: A Trainable Agent for Role-Playing".', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_choosewhatulike_trainable_agents_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def choosewhatulike_trainable_agents_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def choosewhatulike_trainable_agents_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def choosewhatulike_trainable_agents_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def choosewhatulike_trainable_agents_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_choosewhatulike_trainable_agents_available",
    "choosewhatulike_trainable_agents_get_info",
    "choosewhatulike_trainable_agents_memory_add",
    "choosewhatulike_trainable_agents_memory_search",
    "choosewhatulike_trainable_agents_run",
]
