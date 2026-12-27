"""TalyxTerminal integration for OKTIMAS (10962/550) — benchmark.

Upstream : https://github.com/TalyxTerminal/TalyxTerminal
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | grade | report | needle | normalize

What OKTIMAS does with it: A local, open financial terminal: charts, quant research and an AI agent, built from modules. Build limitless. Join our Discord: https://discord.gg/7GZ87RJ8CU.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 10962, 'slug': 'TalyxTerminal/TalyxTerminal', 'name': 'TalyxTerminal', 'license': 'Apache-2.0', 'domain': 'benchmark', 'summary': 'A local, open financial terminal: charts, quant research and an AI agent, built from modules. Build limitless. Join our Discord: https://discord.gg/7GZ87RJ8CU.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_talyxterminal_talyxterminal_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def talyxterminal_talyxterminal_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def talyxterminal_talyxterminal_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def talyxterminal_talyxterminal_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def talyxterminal_talyxterminal_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_talyxterminal_talyxterminal_available",
    "talyxterminal_talyxterminal_get_info",
    "talyxterminal_talyxterminal_memory_add",
    "talyxterminal_talyxterminal_memory_search",
    "talyxterminal_talyxterminal_run",
]
