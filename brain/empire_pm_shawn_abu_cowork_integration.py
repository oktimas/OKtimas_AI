"""Abu Cowork integration for OKTIMAS (3686/550) — model-family.

Upstream : https://github.com/PM-Shawn/Abu-Cowork
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | model_card | config_review | quant_plan | train_plan

What OKTIMAS does with it: Open-source AI office assistant for your desktop: describe the result or file you want in one sentence, and Abu plans and does the rest. Local-first, with Claude, OpenAI, DeepSeek and Ollama.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3686, 'slug': 'PM-Shawn/Abu-Cowork', 'name': 'Abu Cowork', 'license': 'Apache-2.0', 'domain': 'model-family', 'summary': 'Open-source AI office assistant for your desktop: describe the result or file you want in one sentence, and Abu plans and does the rest. Local-first, with Claude, OpenAI, DeepSeek and Ollama.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_pm_shawn_abu_cowork_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def pm_shawn_abu_cowork_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def pm_shawn_abu_cowork_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def pm_shawn_abu_cowork_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def pm_shawn_abu_cowork_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_pm_shawn_abu_cowork_available",
    "pm_shawn_abu_cowork_get_info",
    "pm_shawn_abu_cowork_memory_add",
    "pm_shawn_abu_cowork_memory_search",
    "pm_shawn_abu_cowork_run",
]
