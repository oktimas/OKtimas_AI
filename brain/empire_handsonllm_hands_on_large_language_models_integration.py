"""Hands-On-Large-Language-Models integration for OKTIMAS (68/550) — model-family.

Upstream : https://github.com/HandsOnLLM/Hands-On-Large-Language-Models
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | curriculum | compress | plan | model_card | config_review | quant_plan | train_plan

What OKTIMAS does with it: practical LLM handbook; OKTIMAS gets a practice-task index.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 68, 'slug': 'HandsOnLLM/Hands-On-Large-Language-Models', 'name': 'Hands-On-Large-Language-Models', 'license': 'Apache-2.0', 'domain': 'model-family', 'summary': 'practical LLM handbook; OKTIMAS gets a practice-task index.', 'extra_ops': ['curriculum', 'compress', 'plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_handsonllm_hands_on_large_language_models_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def handsonllm_hands_on_large_language_models_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def handsonllm_hands_on_large_language_models_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def handsonllm_hands_on_large_language_models_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def handsonllm_hands_on_large_language_models_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_handsonllm_hands_on_large_language_models_available",
    "handsonllm_hands_on_large_language_models_get_info",
    "handsonllm_hands_on_large_language_models_memory_add",
    "handsonllm_hands_on_large_language_models_memory_search",
    "handsonllm_hands_on_large_language_models_run",
]
