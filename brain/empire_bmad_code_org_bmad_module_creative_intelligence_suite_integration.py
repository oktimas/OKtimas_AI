"""Bmad Module Creative Intelligence Suite integration for OKTIMAS (4898/550) — agent-architecture.

Upstream : https://github.com/bmad-code-org/bmad-module-creative-intelligence-suite
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: A BMad Method Compliant stand along module that has agents and workflows to help bring out the creativity of the user through various exercises and disciplines. More will come over time - this was meant as a bmad module tech demo.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4898, 'slug': 'bmad-code-org/bmad-module-creative-intelligence-suite', 'name': 'Bmad Module Creative Intelligence Suite', 'license': 'NOASSERTION', 'domain': 'agent-architecture', 'summary': 'A BMad Method Compliant stand along module that has agents and workflows to help bring out the creativity of the user through various exercises and disciplines. More will come over time - this was meant as a bmad module tech demo.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_bmad_code_org_bmad_module_creative_intelligence_suite_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def bmad_code_org_bmad_module_creative_intelligence_suite_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def bmad_code_org_bmad_module_creative_intelligence_suite_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def bmad_code_org_bmad_module_creative_intelligence_suite_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def bmad_code_org_bmad_module_creative_intelligence_suite_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_bmad_code_org_bmad_module_creative_intelligence_suite_available",
    "bmad_code_org_bmad_module_creative_intelligence_suite_get_info",
    "bmad_code_org_bmad_module_creative_intelligence_suite_memory_add",
    "bmad_code_org_bmad_module_creative_intelligence_suite_memory_search",
    "bmad_code_org_bmad_module_creative_intelligence_suite_run",
]
