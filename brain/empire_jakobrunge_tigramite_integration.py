"""Tigramite integration for OKTIMAS (810/550) — causal-inference.

Upstream : https://github.com/jakobrunge/tigramite
License  : unverified
Tier     : native-offline
Ops      : demo | dag_check | ts_features | adjust_set | effect_estimate | refute_estimate | instrument_check

What OKTIMAS does with it: Causal discovery for time series with the PCMCI+ algorithm.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 810, 'slug': 'jakobrunge/tigramite', 'name': 'Tigramite', 'license': 'unverified', 'domain': 'causal-inference', 'summary': 'Causal discovery for time series with the PCMCI+ algorithm.', 'extra_ops': ['dag_check', 'ts_features'], 'link_status': 'unchecked', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_jakobrunge_tigramite_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def jakobrunge_tigramite_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def jakobrunge_tigramite_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def jakobrunge_tigramite_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def jakobrunge_tigramite_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_jakobrunge_tigramite_available",
    "jakobrunge_tigramite_get_info",
    "jakobrunge_tigramite_memory_add",
    "jakobrunge_tigramite_memory_search",
    "jakobrunge_tigramite_run",
]
