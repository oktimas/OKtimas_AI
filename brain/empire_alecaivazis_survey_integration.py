"""survey integration for OKTIMAS (8461/550) — go-ecosystem.

Upstream : https://github.com/AlecAivazis/survey
License  : MIT
Tier     : native-offline
Ops      : demo | go_module_plan | go_service_check | go_binary_budget

What OKTIMAS does with it: survey (AlecAivazis) — service plan, module/interface check and goroutine/memory budget.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8461, 'slug': 'AlecAivazis/survey', 'name': 'survey', 'license': 'MIT', 'domain': 'go-ecosystem', 'summary': 'survey (AlecAivazis) — service plan, module/interface check and goroutine/memory budget.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_alecaivazis_survey_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def alecaivazis_survey_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def alecaivazis_survey_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def alecaivazis_survey_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def alecaivazis_survey_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_alecaivazis_survey_available",
    "alecaivazis_survey_get_info",
    "alecaivazis_survey_memory_add",
    "alecaivazis_survey_memory_search",
    "alecaivazis_survey_run",
]
