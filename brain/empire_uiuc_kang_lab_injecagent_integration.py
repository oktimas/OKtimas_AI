"""InjecAgent integration for OKTIMAS (7881/550) — adversarial-ml.

Upstream : https://github.com/uiuc-kang-lab/InjecAgent
License  : MIT
Tier     : native-offline
Ops      : demo | attack_plan | robustness_check | model_scan_plan

What OKTIMAS does with it: InjecAgent (uiuc-kang-lab) — attack plans, robustness checks and model-scan planning.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7881, 'slug': 'uiuc-kang-lab/InjecAgent', 'name': 'InjecAgent', 'license': 'MIT', 'domain': 'adversarial-ml', 'summary': 'InjecAgent (uiuc-kang-lab) — attack plans, robustness checks and model-scan planning.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (clone from LICENCE)'}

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


def is_uiuc_kang_lab_injecagent_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def uiuc_kang_lab_injecagent_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def uiuc_kang_lab_injecagent_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def uiuc_kang_lab_injecagent_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def uiuc_kang_lab_injecagent_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_uiuc_kang_lab_injecagent_available",
    "uiuc_kang_lab_injecagent_get_info",
    "uiuc_kang_lab_injecagent_memory_add",
    "uiuc_kang_lab_injecagent_memory_search",
    "uiuc_kang_lab_injecagent_run",
]
