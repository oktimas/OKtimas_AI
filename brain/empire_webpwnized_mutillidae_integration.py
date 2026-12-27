"""webpwnized/mutillidae integration for OKTIMAS (9133/550) — vuln-lab.

Upstream : https://github.com/webpwnized/mutillidae
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | lab_deploy_plan | lab_target_check | lab_budget | lab_matrix

What OKTIMAS does with it: mutillidae (webpwnized) — lab deployment plans, target safety checks and lab budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9133, 'slug': 'webpwnized/mutillidae', 'name': 'webpwnized/mutillidae', 'license': 'GPL-3.0', 'domain': 'vuln-lab', 'summary': 'mutillidae (webpwnized) — lab deployment plans, target safety checks and lab budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GPL-3.0 (read from LICENSE)'}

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


def is_webpwnized_mutillidae_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def webpwnized_mutillidae_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def webpwnized_mutillidae_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def webpwnized_mutillidae_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def webpwnized_mutillidae_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_webpwnized_mutillidae_available",
    "webpwnized_mutillidae_get_info",
    "webpwnized_mutillidae_memory_add",
    "webpwnized_mutillidae_memory_search",
    "webpwnized_mutillidae_run",
]
