"""Pi From Scratch integration for OKTIMAS (3553/550) — agent-architecture.

Upstream : https://github.com/SaladDay/pi-from-scratch
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: 600 行 TypeScript 写成的超级迷你版 pi，让你轻松从 0 写出属于你的 pi-agent.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3553, 'slug': 'SaladDay/pi-from-scratch', 'name': 'Pi From Scratch', 'license': 'MIT', 'domain': 'agent-architecture', 'summary': '600 行 TypeScript 写成的超级迷你版 pi，让你轻松从 0 写出属于你的 pi-agent.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_saladday_pi_from_scratch_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def saladday_pi_from_scratch_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def saladday_pi_from_scratch_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def saladday_pi_from_scratch_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def saladday_pi_from_scratch_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_saladday_pi_from_scratch_available",
    "saladday_pi_from_scratch_get_info",
    "saladday_pi_from_scratch_memory_add",
    "saladday_pi_from_scratch_memory_search",
    "saladday_pi_from_scratch_run",
]
