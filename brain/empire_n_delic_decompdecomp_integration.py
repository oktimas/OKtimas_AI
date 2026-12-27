"""Decompdecomp integration for OKTIMAS (10494/550) — agent-architecture.

Upstream : https://github.com/n-delic/decompdecomp
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: A desktop app where AI agents decompile the games you own into C/C++ that rebuilds them byte for byte.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 10494, 'slug': 'n-delic/decompdecomp', 'name': 'Decompdecomp', 'license': 'AGPL-3.0', 'domain': 'agent-architecture', 'summary': 'A desktop app where AI agents decompile the games you own into C/C++ that rebuilds them byte for byte.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GNU Affero General Public License v3.0'}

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


def is_n_delic_decompdecomp_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def n_delic_decompdecomp_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def n_delic_decompdecomp_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def n_delic_decompdecomp_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def n_delic_decompdecomp_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_n_delic_decompdecomp_available",
    "n_delic_decompdecomp_get_info",
    "n_delic_decompdecomp_memory_add",
    "n_delic_decompdecomp_memory_search",
    "n_delic_decompdecomp_run",
]
