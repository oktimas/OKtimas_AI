"""miniF2F integration for OKTIMAS (486/550) — benchmark.

Upstream : https://github.com/openai/miniF2F
License  : unverified
Tier     : native-offline
Ops      : demo | proof_state | grade | report | needle | normalize

What OKTIMAS does with it: Lean theorem benchmark; OKTIMAS gets problem-set ops.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 486, 'slug': 'openai/miniF2F', 'name': 'miniF2F', 'license': 'unverified', 'domain': 'benchmark', 'summary': 'Lean theorem benchmark; OKTIMAS gets problem-set ops.', 'extra_ops': ['proof_state', 'grade', 'report'], 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_openai_minif2f_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def openai_minif2f_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def openai_minif2f_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def openai_minif2f_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def openai_minif2f_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_openai_minif2f_available",
    "openai_minif2f_get_info",
    "openai_minif2f_memory_add",
    "openai_minif2f_memory_search",
    "openai_minif2f_run",
]
