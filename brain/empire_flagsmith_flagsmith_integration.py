"""flagsmith integration for OKTIMAS (6301/550) — feature-flags.

Upstream : https://github.com/Flagsmith/flagsmith
License  : BSD-3-Clause
Tier     : native-offline
Ops      : demo | flag_plan | rollout_pct | variant_assign | exposure_audit

What OKTIMAS does with it: flagsmith (Flagsmith) — flag plan, rollout percentage, variant assignment and exposure audit.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6301, 'slug': 'Flagsmith/flagsmith', 'name': 'flagsmith', 'license': 'BSD-3-Clause', 'domain': 'feature-flags', 'summary': 'flagsmith (Flagsmith) — flag plan, rollout percentage, variant assignment and exposure audit.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'BSD-3-Clause (read from LICENSE.md)'}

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


def is_flagsmith_flagsmith_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def flagsmith_flagsmith_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def flagsmith_flagsmith_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def flagsmith_flagsmith_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def flagsmith_flagsmith_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_flagsmith_flagsmith_available",
    "flagsmith_flagsmith_get_info",
    "flagsmith_flagsmith_memory_add",
    "flagsmith_flagsmith_memory_search",
    "flagsmith_flagsmith_run",
]
