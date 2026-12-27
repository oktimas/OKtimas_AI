"""shadowsocks-libev integration for OKTIMAS (5420/550) — dns-proxy.

Upstream : https://github.com/shadowsocks/shadowsocks-libev
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | proxy_plan | tunnel_plan | tls_plan

What OKTIMAS does with it: Shadowsocks Libev (shadowsocks) — proxy/tunnel planning, TLS policy and connectivity budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5420, 'slug': 'shadowsocks/shadowsocks-libev', 'name': 'shadowsocks-libev', 'license': 'GPL-3.0', 'domain': 'dns-proxy', 'summary': 'Shadowsocks Libev (shadowsocks) — proxy/tunnel planning, TLS policy and connectivity budgets.', 'link_status': 'unchecked', 'license_verified': True, 'license_detail': 'GPL-3.0 (read from LICENSE)'}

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


def is_shadowsocks_shadowsocks_libev_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def shadowsocks_shadowsocks_libev_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def shadowsocks_shadowsocks_libev_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def shadowsocks_shadowsocks_libev_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def shadowsocks_shadowsocks_libev_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_shadowsocks_shadowsocks_libev_available",
    "shadowsocks_shadowsocks_libev_get_info",
    "shadowsocks_shadowsocks_libev_memory_add",
    "shadowsocks_shadowsocks_libev_memory_search",
    "shadowsocks_shadowsocks_libev_run",
]
