"""MAPIE integration for OKTIMAS (814/550) — uncertainty-calibration.

Upstream : https://github.com/scikit-learn-contrib/MAPIE
License  : BSD-3-Clause
Tier     : native-offline
Ops      : demo | conformal_interval | coverage_check | calibration_curve | risk_coverage

What OKTIMAS does with it: Conformal prediction intervals for any scikit-learn regression or classification model.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 814, 'slug': 'scikit-learn-contrib/MAPIE', 'name': 'MAPIE', 'license': 'BSD-3-Clause', 'domain': 'uncertainty-calibration', 'summary': 'Conformal prediction intervals for any scikit-learn regression or classification model.', 'extra_ops': ['conformal_interval', 'coverage_check'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'BSD-3-Clause (read from LICENSE)'}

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


def is_scikit_learn_contrib_mapie_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def scikit_learn_contrib_mapie_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def scikit_learn_contrib_mapie_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def scikit_learn_contrib_mapie_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def scikit_learn_contrib_mapie_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_scikit_learn_contrib_mapie_available",
    "scikit_learn_contrib_mapie_get_info",
    "scikit_learn_contrib_mapie_memory_add",
    "scikit_learn_contrib_mapie_memory_search",
    "scikit_learn_contrib_mapie_run",
]
