"""OLMo integration for OKTIMAS (173/550) — model-family.

Upstream : https://github.com/allenai/OLMo
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | param_count | train_plan | curriculum | model_card | config_review | quant_plan

What OKTIMAS does with it: OLMo (allenai) — model-family integration: OKTIMAS-native ops over the paper/API contract, with memory.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 173, 'slug': 'allenai/OLMo', 'name': 'OLMo', 'license': 'Apache-2.0', 'domain': 'model-family', 'summary': 'OLMo (allenai) — model-family integration: OKTIMAS-native ops over the paper/API contract, with memory.', 'extra_ops': ['param_count', 'train_plan', 'curriculum'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_allenai_olmo_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def allenai_olmo_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def allenai_olmo_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def allenai_olmo_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def allenai_olmo_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_allenai_olmo_available",
    "allenai_olmo_get_info",
    "allenai_olmo_memory_add",
    "allenai_olmo_memory_search",
    "allenai_olmo_run",
]
