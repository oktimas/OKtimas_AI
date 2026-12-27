"""Nginx Proxy Manager integration for OKTIMAS (970/550) — dns-proxy.

Upstream : https://github.com/NginxProxyManager/nginx-proxy-manager
License  : MIT
Tier     : native-offline
Ops      : demo | proxy_plan | cert_plan | tunnel_plan | tls_plan

What OKTIMAS does with it: Web UI for nginx reverse proxies and certificate management.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 970, 'slug': 'NginxProxyManager/nginx-proxy-manager', 'name': 'Nginx Proxy Manager', 'license': 'MIT', 'domain': 'dns-proxy', 'summary': 'Web UI for nginx reverse proxies and certificate management.', 'extra_ops': ['proxy_plan', 'cert_plan'], 'link_status': 'unchecked', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_nginxproxymanager_nginx_proxy_manager_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def nginxproxymanager_nginx_proxy_manager_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def nginxproxymanager_nginx_proxy_manager_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def nginxproxymanager_nginx_proxy_manager_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def nginxproxymanager_nginx_proxy_manager_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_nginxproxymanager_nginx_proxy_manager_available",
    "nginxproxymanager_nginx_proxy_manager_get_info",
    "nginxproxymanager_nginx_proxy_manager_memory_add",
    "nginxproxymanager_nginx_proxy_manager_memory_search",
    "nginxproxymanager_nginx_proxy_manager_run",
]
