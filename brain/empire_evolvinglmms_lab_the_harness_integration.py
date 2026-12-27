"""The Harness integration for OKTIMAS (4624/550) — memory.

Upstream : https://github.com/EvolvingLMMs-Lab/the-harness
License  : MIT
Tier     : native-offline
Ops      : demo | rank | chunk | temporal | compress

What OKTIMAS does with it: An autonomous agent that lives and grows with you.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4624, 'slug': 'EvolvingLMMs-Lab/the-harness', 'name': 'The Harness', 'license': 'MIT', 'domain': 'memory', 'summary': 'An autonomous agent that lives and grows with you.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_evolvinglmms_lab_the_harness_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def evolvinglmms_lab_the_harness_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def evolvinglmms_lab_the_harness_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def evolvinglmms_lab_the_harness_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def evolvinglmms_lab_the_harness_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_evolvinglmms_lab_the_harness_available",
    "evolvinglmms_lab_the_harness_get_info",
    "evolvinglmms_lab_the_harness_memory_add",
    "evolvinglmms_lab_the_harness_memory_search",
    "evolvinglmms_lab_the_harness_run",
]
