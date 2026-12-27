"""chemotion ELN integration for OKTIMAS (3201/550) — quality-management.

Upstream : https://github.com/ComPlat/chemotion_ELN
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | spc_chart | process_capability | fmea_rpn | capa_plan

What OKTIMAS does with it: Chemotion electronic lab notebook for chemistry with sample tracking

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3201, 'slug': 'ComPlat/chemotion_ELN', 'name': 'chemotion ELN', 'license': 'AGPL-3.0', 'domain': 'quality-management', 'summary': 'Chemotion electronic lab notebook for chemistry with sample tracking', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'AGPL-3.0 (read from LICENSE)'}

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


def is_complat_chemotion_eln_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def complat_chemotion_eln_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def complat_chemotion_eln_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def complat_chemotion_eln_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def complat_chemotion_eln_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_complat_chemotion_eln_available",
    "complat_chemotion_eln_get_info",
    "complat_chemotion_eln_memory_add",
    "complat_chemotion_eln_memory_search",
    "complat_chemotion_eln_run",
]
