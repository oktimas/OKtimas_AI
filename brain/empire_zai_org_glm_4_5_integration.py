"""GLM-4.5 integration for OKTIMAS (167/550) — model-family.

Upstream : https://github.com/zai-org/GLM-4.5
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | param_count | context_budget | config_review | model_card | quant_plan | train_plan

What OKTIMAS does with it: GLM-4.5 (zai-org) — model-family integration: OKTIMAS-native ops over the paper/API contract, with memory.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 167, 'slug': 'zai-org/GLM-4.5', 'name': 'GLM-4.5', 'license': 'Apache-2.0', 'domain': 'model-family', 'summary': 'GLM-4.5 (zai-org) — model-family integration: OKTIMAS-native ops over the paper/API contract, with memory.', 'extra_ops': ['param_count', 'context_budget', 'config_review'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_zai_org_glm_4_5_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def zai_org_glm_4_5_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def zai_org_glm_4_5_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def zai_org_glm_4_5_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def zai_org_glm_4_5_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_zai_org_glm_4_5_available",
    "zai_org_glm_4_5_get_info",
    "zai_org_glm_4_5_memory_add",
    "zai_org_glm_4_5_memory_search",
    "zai_org_glm_4_5_run",
]
