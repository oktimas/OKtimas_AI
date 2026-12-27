"""ADHD integration for OKTIMAS (2783/550) — agent-skills.

Upstream : https://github.com/UditAkhourii/adhd
License  : MIT
Tier     : native-offline
Ops      : demo | skill_plan | skill_manifest_check | skill_token_budget | skill_matrix

What OKTIMAS does with it: Skill for coding agents using tree-of-thought with pruning built on the Claude and Codex Agent SDK.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2783, 'slug': 'UditAkhourii/adhd', 'name': 'ADHD', 'license': 'MIT', 'domain': 'agent-skills', 'summary': 'Skill for coding agents using tree-of-thought with pruning built on the Claude and Codex Agent SDK.', 'extra_ops': ['skill_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_uditakhourii_adhd_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def uditakhourii_adhd_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def uditakhourii_adhd_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def uditakhourii_adhd_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def uditakhourii_adhd_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_uditakhourii_adhd_available",
    "uditakhourii_adhd_get_info",
    "uditakhourii_adhd_memory_add",
    "uditakhourii_adhd_memory_search",
    "uditakhourii_adhd_run",
]
