"""awesome-legal-nlp integration for OKTIMAS (7922/550) — legaltech.

Upstream : https://github.com/maastrichtlawtech/awesome-legal-nlp
License  : MIT
Tier     : native-offline
Ops      : demo | legal_plan | citation_check | legal_doc_schema

What OKTIMAS does with it: Awesome-legal-nlp (maastrichtlawtech) — legal workflow plans, citation checks and legal document schemas.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7922, 'slug': 'maastrichtlawtech/awesome-legal-nlp', 'name': 'awesome-legal-nlp', 'license': 'MIT', 'domain': 'legaltech', 'summary': 'Awesome-legal-nlp (maastrichtlawtech) — legal workflow plans, citation checks and legal document schemas.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (LICENSE fetched from master)'}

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


def is_maastrichtlawtech_awesome_legal_nlp_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def maastrichtlawtech_awesome_legal_nlp_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def maastrichtlawtech_awesome_legal_nlp_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def maastrichtlawtech_awesome_legal_nlp_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def maastrichtlawtech_awesome_legal_nlp_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_maastrichtlawtech_awesome_legal_nlp_available",
    "maastrichtlawtech_awesome_legal_nlp_get_info",
    "maastrichtlawtech_awesome_legal_nlp_memory_add",
    "maastrichtlawtech_awesome_legal_nlp_memory_search",
    "maastrichtlawtech_awesome_legal_nlp_run",
]
