"""AIDA integration for OKTIMAS (12234/550) — benchmark.

Upstream : https://github.com/Vasco0x4/AIDA
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | grade | report | needle | normalize

What OKTIMAS does with it: Turn any LLM into an autonomous pentester. You define the scope, the agent does the work, you review the findings.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 12234, 'slug': 'Vasco0x4/AIDA', 'name': 'AIDA', 'license': 'AGPL-3.0', 'domain': 'benchmark', 'summary': 'Turn any LLM into an autonomous pentester. You define the scope, the agent does the work, you review the findings.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GNU Affero General Public License v3.0'}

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


def is_vasco0x4_aida_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def vasco0x4_aida_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def vasco0x4_aida_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def vasco0x4_aida_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def vasco0x4_aida_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_vasco0x4_aida_available",
    "vasco0x4_aida_get_info",
    "vasco0x4_aida_memory_add",
    "vasco0x4_aida_memory_search",
    "vasco0x4_aida_run",
]
