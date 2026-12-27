"""Circuitplan Com integration for OKTIMAS (10218/550) — world-model.

Upstream : https://github.com/boraiks/circuitplan.com
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | rollout | mcts | compare

What OKTIMAS does with it: Snap your schematic. Build it on a breadboard, step by step.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 10218, 'slug': 'boraiks/circuitplan.com', 'name': 'Circuitplan Com', 'license': 'AGPL-3.0', 'domain': 'world-model', 'summary': 'Snap your schematic. Build it on a breadboard, step by step.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GNU Affero General Public License v3.0'}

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


def is_boraiks_circuitplan_com_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def boraiks_circuitplan_com_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def boraiks_circuitplan_com_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def boraiks_circuitplan_com_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def boraiks_circuitplan_com_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_boraiks_circuitplan_com_available",
    "boraiks_circuitplan_com_get_info",
    "boraiks_circuitplan_com_memory_add",
    "boraiks_circuitplan_com_memory_search",
    "boraiks_circuitplan_com_run",
]
