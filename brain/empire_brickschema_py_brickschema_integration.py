"""py-brickschema integration for OKTIMAS (3889/550) — industrial-scada.

Upstream : https://github.com/BrickSchema/py-brickschema
License  : BSD-3-Clause
Tier     : native-offline
Ops      : demo | scada_plan | point_map_schema | protocol_check

What OKTIMAS does with it: Py-brickschema (BrickSchema) — SCADA/OT integration plans, point maps and protocol checks.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3889, 'slug': 'BrickSchema/py-brickschema', 'name': 'py-brickschema', 'license': 'BSD-3-Clause', 'domain': 'industrial-scada', 'summary': 'Py-brickschema (BrickSchema) — SCADA/OT integration plans, point maps and protocol checks.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'BSD-3-Clause (read from LICENSE)'}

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


def is_brickschema_py_brickschema_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def brickschema_py_brickschema_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def brickschema_py_brickschema_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def brickschema_py_brickschema_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def brickschema_py_brickschema_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_brickschema_py_brickschema_available",
    "brickschema_py_brickschema_get_info",
    "brickschema_py_brickschema_memory_add",
    "brickschema_py_brickschema_memory_search",
    "brickschema_py_brickschema_run",
]
