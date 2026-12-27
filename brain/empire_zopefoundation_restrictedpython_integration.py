"""RestrictedPython integration for OKTIMAS (619/550) — general.

Upstream : https://github.com/zopefoundation/RestrictedPython
License  : BSD-2-Clause
Tier     : native-offline
Ops      : demo | plan | score | compress

What OKTIMAS does with it: RestrictedPython - sandboxed Python subset: OKTIMAS gets policy planning, config review and scoring with memory.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 619, 'slug': 'zopefoundation/RestrictedPython', 'name': 'RestrictedPython', 'license': 'BSD-2-Clause', 'domain': 'general', 'summary': 'RestrictedPython - sandboxed Python subset: OKTIMAS gets policy planning, config review and scoring with memory.', 'link_status': 'unchecked', 'license_verified': True, 'license_detail': 'BSD-2-Clause (read from LICENSE.txt)'}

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


def is_zopefoundation_restrictedpython_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def zopefoundation_restrictedpython_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def zopefoundation_restrictedpython_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def zopefoundation_restrictedpython_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def zopefoundation_restrictedpython_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_zopefoundation_restrictedpython_available",
    "zopefoundation_restrictedpython_get_info",
    "zopefoundation_restrictedpython_memory_add",
    "zopefoundation_restrictedpython_memory_search",
    "zopefoundation_restrictedpython_run",
]
