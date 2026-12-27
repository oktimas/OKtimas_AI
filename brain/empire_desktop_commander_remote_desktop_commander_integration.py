"""Remote Desktop Commander integration for OKTIMAS (10434/550) — inference-serving.

Upstream : https://github.com/desktop-commander/remote-desktop-commander
License  : MIT
Tier     : native-offline
Ops      : demo | capacity | quant_plan | config_review

What OKTIMAS does with it: Official remote MCP server for Desktop Commander — connect claude.ai, ChatGPT, Cursor and more to your own computer over OAuth.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 10434, 'slug': 'desktop-commander/remote-desktop-commander', 'name': 'Remote Desktop Commander', 'license': 'MIT', 'domain': 'inference-serving', 'summary': 'Official remote MCP server for Desktop Commander — connect claude.ai, ChatGPT, Cursor and more to your own computer over OAuth.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_desktop_commander_remote_desktop_commander_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def desktop_commander_remote_desktop_commander_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def desktop_commander_remote_desktop_commander_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def desktop_commander_remote_desktop_commander_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def desktop_commander_remote_desktop_commander_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_desktop_commander_remote_desktop_commander_available",
    "desktop_commander_remote_desktop_commander_get_info",
    "desktop_commander_remote_desktop_commander_memory_add",
    "desktop_commander_remote_desktop_commander_memory_search",
    "desktop_commander_remote_desktop_commander_run",
]
