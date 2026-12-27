"""nupic-legacy integration for OKTIMAS (449/550) — neuro-symbolic.

Upstream : https://github.com/numenta/nupic-legacy
License  : MIT
Tier     : native-offline
Ops      : demo | sdr | score | plan | episode_stats | compress

What OKTIMAS does with it: HTM platform legacy; OKTIMAS gets anomaly ops.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 449, 'slug': 'numenta/nupic-legacy', 'name': 'nupic-legacy', 'license': 'MIT', 'domain': 'neuro-symbolic', 'summary': 'HTM platform legacy; OKTIMAS gets anomaly ops.', 'extra_ops': ['sdr', 'score'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE.txt)'}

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


def is_numenta_nupic_legacy_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def numenta_nupic_legacy_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def numenta_nupic_legacy_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def numenta_nupic_legacy_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def numenta_nupic_legacy_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_numenta_nupic_legacy_available",
    "numenta_nupic_legacy_get_info",
    "numenta_nupic_legacy_memory_add",
    "numenta_nupic_legacy_memory_search",
    "numenta_nupic_legacy_run",
]
