"""Tsidp integration for OKTIMAS (3612/550) — inference-serving.

Upstream : https://github.com/tailscale/tsidp
License  : BSD-3-Clause
Tier     : native-offline
Ops      : demo | capacity | quant_plan | config_review

What OKTIMAS does with it: A simple OIDC / OAuth Identity Provider (IdP) server for your tailnet.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3612, 'slug': 'tailscale/tsidp', 'name': 'Tsidp', 'license': 'BSD-3-Clause', 'domain': 'inference-serving', 'summary': 'A simple OIDC / OAuth Identity Provider (IdP) server for your tailnet.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'BSD 3-Clause "New" or "Revised" License'}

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


def is_tailscale_tsidp_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def tailscale_tsidp_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def tailscale_tsidp_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def tailscale_tsidp_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def tailscale_tsidp_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_tailscale_tsidp_available",
    "tailscale_tsidp_get_info",
    "tailscale_tsidp_memory_add",
    "tailscale_tsidp_memory_search",
    "tailscale_tsidp_run",
]
