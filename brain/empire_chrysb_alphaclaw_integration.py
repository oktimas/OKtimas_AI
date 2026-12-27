"""Alphaclaw integration for OKTIMAS (3341/550) — long-context.

Upstream : https://github.com/chrysb/alphaclaw
License  : MIT
Tier     : native-offline
Ops      : demo | long_context_probe | chunk | compress

What OKTIMAS does with it: The ultimate setup harness for OpenClaw. Deploy in minutes. Stay running for months. No CLI required.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3341, 'slug': 'chrysb/alphaclaw', 'name': 'Alphaclaw', 'license': 'MIT', 'domain': 'long-context', 'summary': 'The ultimate setup harness for OpenClaw. Deploy in minutes. Stay running for months. No CLI required.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_chrysb_alphaclaw_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def chrysb_alphaclaw_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def chrysb_alphaclaw_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def chrysb_alphaclaw_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def chrysb_alphaclaw_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_chrysb_alphaclaw_available",
    "chrysb_alphaclaw_get_info",
    "chrysb_alphaclaw_memory_add",
    "chrysb_alphaclaw_memory_search",
    "chrysb_alphaclaw_run",
]
