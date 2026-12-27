"""judge0 integration for OKTIMAS (610/550) — general.

Upstream : https://github.com/judge0/judge0
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | plan | score | compress

What OKTIMAS does with it: Judge0 - online code execution system: OKTIMAS gets sandbox planning, config review and episode stats with memory. No upstream source copied.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 610, 'slug': 'judge0/judge0', 'name': 'judge0', 'license': 'GPL-3.0', 'domain': 'general', 'summary': 'Judge0 - online code execution system: OKTIMAS gets sandbox planning, config review and episode stats with memory. No upstream source copied.', 'link_status': 'unchecked', 'license_verified': True, 'license_detail': 'GPL-3.0 (read from LICENSE)'}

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


def is_judge0_judge0_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def judge0_judge0_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def judge0_judge0_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def judge0_judge0_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def judge0_judge0_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_judge0_judge0_available",
    "judge0_judge0_get_info",
    "judge0_judge0_memory_add",
    "judge0_judge0_memory_search",
    "judge0_judge0_run",
]
