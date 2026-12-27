"""BIMserver integration for OKTIMAS (3206/550) — bim-plm.

Upstream : https://github.com/opensourceBIM/BIMserver
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | model_check | quantity_takeoff | handover_plan

What OKTIMAS does with it: BIMserver model server with IFC revision control and checkouts

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3206, 'slug': 'opensourceBIM/BIMserver', 'name': 'BIMserver', 'license': 'AGPL-3.0', 'domain': 'bim-plm', 'summary': 'BIMserver model server with IFC revision control and checkouts', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'AGPL-3.0 (read from LICENSE)'}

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


def is_opensourcebim_bimserver_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def opensourcebim_bimserver_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def opensourcebim_bimserver_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def opensourcebim_bimserver_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def opensourcebim_bimserver_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_opensourcebim_bimserver_available",
    "opensourcebim_bimserver_get_info",
    "opensourcebim_bimserver_memory_add",
    "opensourcebim_bimserver_memory_search",
    "opensourcebim_bimserver_run",
]
