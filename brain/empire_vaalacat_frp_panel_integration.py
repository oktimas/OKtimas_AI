"""Frp Panel integration for OKTIMAS (350 · VaalaCat/frp-panel) — dns-proxy.

Upstream : https://github.com/VaalaCat/frp-panel
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | proxy_plan | tunnel_plan | tls_plan

What OKTIMAS does with it: a multi node frp webui and for https://github.com/fatedier/frp server and client management, which makes this project a Cloudflare Tunnel/Tailscale Funnel/Ngork platform and agent open… — planning, validation and estimation over the public contract.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'VaalaCat/frp-panel', 'name': 'Frp Panel', 'license': 'AGPL-3.0', 'domain': 'dns-proxy', 'summary': 'a multi node frp webui and for https://github.com/fatedier/frp server and client management, which makes this project a Cloudflare Tunnel/Tailscale Funnel/Ngork platform and agent open… — planning, validation and estimation over the public contract.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'GNU Affero General Public License v3.0', 'link_status': 'ok', 'user_num': 350, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/VaalaCat/frp-panel', 'stars': 1893, 'language': 'TypeScript', 'size_kb': 24830, 'default_branch': 'main', 'pushed_at': '2026-12-20T09:05:08Z', 'archived': False, 'w2': True, 'num': 10675}

SLUG = SPEC["slug"]
SLUG_ID = _er.slug_of(SPEC)
INFO = {
    "name": SPEC["name"],
    "slug": SLUG,
    "url": SPEC.get("url", ""),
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
    "stars": SPEC.get("stars", 0),
    "language": SPEC.get("language", ""),
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_vaalacat_frp_panel_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def vaalacat_frp_panel_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def vaalacat_frp_panel_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def vaalacat_frp_panel_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def vaalacat_frp_panel_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_vaalacat_frp_panel_available", "vaalacat_frp_panel_get_info",
    "vaalacat_frp_panel_memory_add", "vaalacat_frp_panel_memory_search", "vaalacat_frp_panel_run",
]
