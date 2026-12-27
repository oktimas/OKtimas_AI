"""calf integration for OKTIMAS (4897/550) — music-programming.

Upstream : https://github.com/calf-studio-gear/calf
License  : LGPL-2.1
Tier     : native-offline
Ops      : demo | synth_plan | dsp_budget | patch_check

What OKTIMAS does with it: Calf (calf-studio-gear) — synthesis/DSP graph plans, CPU budgets and patch validation.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4897, 'slug': 'calf-studio-gear/calf', 'name': 'calf', 'license': 'LGPL-2.1', 'domain': 'music-programming', 'summary': 'Calf (calf-studio-gear) — synthesis/DSP graph plans, CPU budgets and patch validation.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'LGPL-2.1 (read from COPYING)'}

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


def is_calf_studio_gear_calf_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def calf_studio_gear_calf_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def calf_studio_gear_calf_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def calf_studio_gear_calf_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def calf_studio_gear_calf_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_calf_studio_gear_calf_available",
    "calf_studio_gear_calf_get_info",
    "calf_studio_gear_calf_memory_add",
    "calf_studio_gear_calf_memory_search",
    "calf_studio_gear_calf_run",
]
