"""ejs integration for OKTIMAS (5680/550) — templating.

Upstream : https://github.com/mde/ejs
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | template_plan | template_safety_audit | scaffold_plan

What OKTIMAS does with it: Ejs (mde) — template plan, safety audit and scaffold generation.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5680, 'slug': 'mde/ejs', 'name': 'ejs', 'license': 'Apache-2.0', 'domain': 'templating', 'summary': 'Ejs (mde) — template plan, safety audit and scaffold generation.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_mde_ejs_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def mde_ejs_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def mde_ejs_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def mde_ejs_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def mde_ejs_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_mde_ejs_available",
    "mde_ejs_get_info",
    "mde_ejs_memory_add",
    "mde_ejs_memory_search",
    "mde_ejs_run",
]
