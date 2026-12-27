"""Pi Agent Desktop integration for OKTIMAS (10581/550) — agent-architecture.

Upstream : https://github.com/Chasen-Liao/pi-agent-desktop
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: Pi Agent Desktop — 基于 Electron 的 Pi 编程智能体桌面客户端 (衍生自 pi-web).

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 10581, 'slug': 'Chasen-Liao/pi-agent-desktop', 'name': 'Pi Agent Desktop', 'license': 'MIT', 'domain': 'agent-architecture', 'summary': 'Pi Agent Desktop — 基于 Electron 的 Pi 编程智能体桌面客户端 (衍生自 pi-web).', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_chasen_liao_pi_agent_desktop_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def chasen_liao_pi_agent_desktop_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def chasen_liao_pi_agent_desktop_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def chasen_liao_pi_agent_desktop_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def chasen_liao_pi_agent_desktop_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_chasen_liao_pi_agent_desktop_available",
    "chasen_liao_pi_agent_desktop_get_info",
    "chasen_liao_pi_agent_desktop_memory_add",
    "chasen_liao_pi_agent_desktop_memory_search",
    "chasen_liao_pi_agent_desktop_run",
]
