"""pure-data integration for OKTIMAS (3659/550) — music-programming.

Upstream : https://github.com/pure-data/pure-data
License  : BSD-2-Clause
Tier     : native-offline
Ops      : demo | synth_plan | dsp_budget | patch_check

What OKTIMAS does with it: Pure-data (pure-data) — synthesis/DSP graph plans, CPU budgets and patch validation.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3659, 'slug': 'pure-data/pure-data', 'name': 'pure-data', 'license': 'BSD-2-Clause', 'domain': 'music-programming', 'summary': 'Pure-data (pure-data) — synthesis/DSP graph plans, CPU budgets and patch validation.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'BSD-2-Clause (read from LICENSE.txt)'}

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


def is_pure_data_pure_data_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def pure_data_pure_data_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def pure_data_pure_data_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def pure_data_pure_data_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def pure_data_pure_data_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_pure_data_pure_data_available",
    "pure_data_pure_data_get_info",
    "pure_data_pure_data_memory_add",
    "pure_data_pure_data_memory_search",
    "pure_data_pure_data_run",
]
