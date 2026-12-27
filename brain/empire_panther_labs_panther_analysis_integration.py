"""panther-labs/panther-analysis integration for OKTIMAS (9038/550) — detection-engineering.

Upstream : https://github.com/panther-labs/panther-analysis
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | det_rule_plan | det_rule_check | det_coverage_matrix | det_test_budget

What OKTIMAS does with it: panther-analysis (panther-labs) — detection rule plans, rule-conversion checks and ATT&CK coverage matrices.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9038, 'slug': 'panther-labs/panther-analysis', 'name': 'panther-labs/panther-analysis', 'license': 'Apache-2.0', 'domain': 'detection-engineering', 'summary': 'panther-analysis (panther-labs) — detection rule plans, rule-conversion checks and ATT&CK coverage matrices.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE.txt)'}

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


def is_panther_labs_panther_analysis_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def panther_labs_panther_analysis_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def panther_labs_panther_analysis_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def panther_labs_panther_analysis_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def panther_labs_panther_analysis_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_panther_labs_panther_analysis_available",
    "panther_labs_panther_analysis_get_info",
    "panther_labs_panther_analysis_memory_add",
    "panther_labs_panther_analysis_memory_search",
    "panther_labs_panther_analysis_run",
]
