"""Pi Net integration for OKTIMAS (7261/550) — agent-architecture.

Upstream : https://github.com/AIDotNet/pi.net
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: Pi.NET 是 Pi 的 .NET 10 移植版。Pi 是一个极简、可扩展的 Agent harness（TypeScript monorepo，约 25.3 万行），本项目把它的核心库逐一移植到 dotnet 8,9,10,11 ，让 .NET 生态用上同一套能力。.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7261, 'slug': 'AIDotNet/pi.net', 'name': 'Pi Net', 'license': 'MIT', 'domain': 'agent-architecture', 'summary': 'Pi.NET 是 Pi 的 .NET 10 移植版。Pi 是一个极简、可扩展的 Agent harness（TypeScript monorepo，约 25.3 万行），本项目把它的核心库逐一移植到 dotnet 8,9,10,11 ，让 .NET 生态用上同一套能力。.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_aidotnet_pi_net_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def aidotnet_pi_net_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def aidotnet_pi_net_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def aidotnet_pi_net_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def aidotnet_pi_net_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_aidotnet_pi_net_available",
    "aidotnet_pi_net_get_info",
    "aidotnet_pi_net_memory_add",
    "aidotnet_pi_net_memory_search",
    "aidotnet_pi_net_run",
]
