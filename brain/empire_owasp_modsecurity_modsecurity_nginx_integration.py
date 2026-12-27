"""owasp-modsecurity/ModSecurity-nginx integration for OKTIMAS (8879/550) — waf.

Upstream : https://github.com/owasp-modsecurity/ModSecurity-nginx
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | waf_deploy_plan | rule_check | waf_budget

What OKTIMAS does with it: ModSecurity-nginx (owasp-modsecurity) — WAF deployment plans, rule checks and capacity budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8879, 'slug': 'owasp-modsecurity/ModSecurity-nginx', 'name': 'owasp-modsecurity/ModSecurity-nginx', 'license': 'Apache-2.0', 'domain': 'waf', 'summary': 'ModSecurity-nginx (owasp-modsecurity) — WAF deployment plans, rule checks and capacity budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_owasp_modsecurity_modsecurity_nginx_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def owasp_modsecurity_modsecurity_nginx_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def owasp_modsecurity_modsecurity_nginx_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def owasp_modsecurity_modsecurity_nginx_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def owasp_modsecurity_modsecurity_nginx_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_owasp_modsecurity_modsecurity_nginx_available",
    "owasp_modsecurity_modsecurity_nginx_get_info",
    "owasp_modsecurity_modsecurity_nginx_memory_add",
    "owasp_modsecurity_modsecurity_nginx_memory_search",
    "owasp_modsecurity_modsecurity_nginx_run",
]
