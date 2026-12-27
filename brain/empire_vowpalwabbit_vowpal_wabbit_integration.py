"""vowpal_wabbit integration for OKTIMAS (8394/550) — anomaly-detection.

Upstream : https://github.com/VowpalWabbit/vowpal_wabbit
License  : BSD-3-Clause
Tier     : native-offline
Ops      : demo | anomaly_scan | detect_threshold | window_stats | alert_plan

What OKTIMAS does with it: vowpal_wabbit (VowpalWabbit) — detector plan, threshold/contamination check and scoring budget.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8394, 'slug': 'VowpalWabbit/vowpal_wabbit', 'name': 'vowpal_wabbit', 'license': 'BSD-3-Clause', 'domain': 'anomaly-detection', 'summary': 'vowpal_wabbit (VowpalWabbit) — detector plan, threshold/contamination check and scoring budget.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'BSD-3-Clause (read from LICENSE)'}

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


def is_vowpalwabbit_vowpal_wabbit_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def vowpalwabbit_vowpal_wabbit_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def vowpalwabbit_vowpal_wabbit_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def vowpalwabbit_vowpal_wabbit_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def vowpalwabbit_vowpal_wabbit_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_vowpalwabbit_vowpal_wabbit_available",
    "vowpalwabbit_vowpal_wabbit_get_info",
    "vowpalwabbit_vowpal_wabbit_memory_add",
    "vowpalwabbit_vowpal_wabbit_memory_search",
    "vowpalwabbit_vowpal_wabbit_run",
]
