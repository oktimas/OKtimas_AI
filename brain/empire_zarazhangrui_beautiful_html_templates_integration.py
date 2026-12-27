"""Beautiful HTML Templates integration for OKTIMAS (2698/550) — templating.

Upstream : https://github.com/zarazhangrui/beautiful-html-templates
License  : MIT
Tier     : native-offline
Ops      : demo | template_plan | template_safety_audit | scaffold_plan

What OKTIMAS does with it: Library of HTML slide templates so any coding agent can pick the right one and produce a beautiful deck.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2698, 'slug': 'zarazhangrui/beautiful-html-templates', 'name': 'Beautiful HTML Templates', 'license': 'MIT', 'domain': 'templating', 'summary': 'Library of HTML slide templates so any coding agent can pick the right one and produce a beautiful deck.', 'extra_ops': ['template_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_zarazhangrui_beautiful_html_templates_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def zarazhangrui_beautiful_html_templates_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def zarazhangrui_beautiful_html_templates_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def zarazhangrui_beautiful_html_templates_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def zarazhangrui_beautiful_html_templates_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_zarazhangrui_beautiful_html_templates_available",
    "zarazhangrui_beautiful_html_templates_get_info",
    "zarazhangrui_beautiful_html_templates_memory_add",
    "zarazhangrui_beautiful_html_templates_memory_search",
    "zarazhangrui_beautiful_html_templates_run",
]
