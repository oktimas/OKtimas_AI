"""ml-ferret integration for OKTIMAS (6330/550) — browser-automation.

Upstream : https://github.com/apple-aiml-research/ml-ferret
License  : unverified
Tier     : native-offline
Ops      : demo | automation_plan | stealth_check | session_budget

What OKTIMAS does with it: ml-ferret (apple-aiml-research) — automation step plan, stealth/session budget and selector robustness.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6330, 'slug': 'apple-aiml-research/ml-ferret', 'name': 'ml-ferret', 'license': 'unverified', 'domain': 'browser-automation', 'summary': 'ml-ferret (apple-aiml-research) — automation step plan, stealth/session budget and selector robustness.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_apple_aiml_research_ml_ferret_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def apple_aiml_research_ml_ferret_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def apple_aiml_research_ml_ferret_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def apple_aiml_research_ml_ferret_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def apple_aiml_research_ml_ferret_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_apple_aiml_research_ml_ferret_available",
    "apple_aiml_research_ml_ferret_get_info",
    "apple_aiml_research_ml_ferret_memory_add",
    "apple_aiml_research_ml_ferret_memory_search",
    "apple_aiml_research_ml_ferret_run",
]
