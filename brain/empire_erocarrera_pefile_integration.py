"""erocarrera/pefile integration for OKTIMAS (8864/550) — reverse-engineering.

Upstream : https://github.com/erocarrera/pefile
License  : MIT
Tier     : native-offline
Ops      : demo | re_session_plan | re_binary_check | re_budget

What OKTIMAS does with it: pefile (erocarrera) — disassembly session plans, binary-format checks and analysis budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8864, 'slug': 'erocarrera/pefile', 'name': 'erocarrera/pefile', 'license': 'MIT', 'domain': 'reverse-engineering', 'summary': 'pefile (erocarrera) — disassembly session plans, binary-format checks and analysis budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_erocarrera_pefile_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def erocarrera_pefile_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def erocarrera_pefile_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def erocarrera_pefile_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def erocarrera_pefile_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_erocarrera_pefile_available",
    "erocarrera_pefile_get_info",
    "erocarrera_pefile_memory_add",
    "erocarrera_pefile_memory_search",
    "erocarrera_pefile_run",
]
