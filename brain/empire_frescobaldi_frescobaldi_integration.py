"""frescobaldi integration for OKTIMAS (3652/550) — music-notation.

Upstream : https://github.com/frescobaldi/frescobaldi
License  : GPL-2.0
Tier     : native-offline
Ops      : demo | score_plan | notation_check | notation_export_matrix

What OKTIMAS does with it: Frescobaldi (frescobaldi) — score production plans, notation validity checks and export-format matrices.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3652, 'slug': 'frescobaldi/frescobaldi', 'name': 'frescobaldi', 'license': 'GPL-2.0', 'domain': 'music-notation', 'summary': 'Frescobaldi (frescobaldi) — score production plans, notation validity checks and export-format matrices.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GPL-2.0 (read from LICENSE)'}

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


def is_frescobaldi_frescobaldi_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def frescobaldi_frescobaldi_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def frescobaldi_frescobaldi_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def frescobaldi_frescobaldi_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def frescobaldi_frescobaldi_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_frescobaldi_frescobaldi_available",
    "frescobaldi_frescobaldi_get_info",
    "frescobaldi_frescobaldi_memory_add",
    "frescobaldi_frescobaldi_memory_search",
    "frescobaldi_frescobaldi_run",
]
