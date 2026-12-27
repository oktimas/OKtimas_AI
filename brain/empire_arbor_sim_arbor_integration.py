"""arbor integration for OKTIMAS (447/550) — neuro-symbolic.

Upstream : https://github.com/arbor-sim/arbor
License  : BSD-3-Clause
Tier     : native-offline
Ops      : demo | lif | arch_cost | spike_encode | plan | score | episode_stats | compress

What OKTIMAS does with it: arbor neural simulator; OKTIMAS gets morphology ops.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 447, 'slug': 'arbor-sim/arbor', 'name': 'arbor', 'license': 'BSD-3-Clause', 'domain': 'neuro-symbolic', 'summary': 'arbor neural simulator; OKTIMAS gets morphology ops.', 'extra_ops': ['lif', 'arch_cost', 'spike_encode'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'BSD-3-Clause (read from LICENSE)'}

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


def is_arbor_sim_arbor_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def arbor_sim_arbor_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def arbor_sim_arbor_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def arbor_sim_arbor_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def arbor_sim_arbor_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_arbor_sim_arbor_available",
    "arbor_sim_arbor_get_info",
    "arbor_sim_arbor_memory_add",
    "arbor_sim_arbor_memory_search",
    "arbor_sim_arbor_run",
]
