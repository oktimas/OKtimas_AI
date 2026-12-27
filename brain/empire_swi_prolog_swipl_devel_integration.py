"""swipl-devel integration for OKTIMAS (470/550) — neuro-symbolic.

Upstream : https://github.com/SWI-Prolog/swipl-devel
License  : BSD-2-Clause
Tier     : native-offline
Ops      : demo | asp | graph_extract | plan | score | episode_stats | compress

What OKTIMAS does with it: Prolog system; OKTIMAS gets logic-query ops.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 470, 'slug': 'SWI-Prolog/swipl-devel', 'name': 'swipl-devel', 'license': 'BSD-2-Clause', 'domain': 'neuro-symbolic', 'summary': 'Prolog system; OKTIMAS gets logic-query ops.', 'extra_ops': ['asp', 'graph_extract'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'BSD-2-Clause (read from LICENSE)'}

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


def is_swi_prolog_swipl_devel_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def swi_prolog_swipl_devel_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def swi_prolog_swipl_devel_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def swi_prolog_swipl_devel_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def swi_prolog_swipl_devel_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_swi_prolog_swipl_devel_available",
    "swi_prolog_swipl_devel_get_info",
    "swi_prolog_swipl_devel_memory_add",
    "swi_prolog_swipl_devel_memory_search",
    "swi_prolog_swipl_devel_run",
]
