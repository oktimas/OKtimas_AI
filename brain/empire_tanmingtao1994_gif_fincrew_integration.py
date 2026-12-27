"""Fincrew integration for OKTIMAS (7251/550) — self-improvement.

Upstream : https://github.com/tanmingtao1994-gif/fincrew
License  : unverified
Tier     : native-offline
Ops      : demo | islands | mutations | fitness_gate | score | compress

What OKTIMAS does with it: A self-evolving multi-agent financial assistant powered by OpenClaw.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7251, 'slug': 'tanmingtao1994-gif/fincrew', 'name': 'Fincrew', 'license': 'unverified', 'domain': 'self-improvement', 'summary': 'A self-evolving multi-agent financial assistant powered by OpenClaw.', 'link_status': 'ok', 'license_verified': False, 'license_detail': ''}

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


def is_tanmingtao1994_gif_fincrew_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def tanmingtao1994_gif_fincrew_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def tanmingtao1994_gif_fincrew_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def tanmingtao1994_gif_fincrew_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def tanmingtao1994_gif_fincrew_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_tanmingtao1994_gif_fincrew_available",
    "tanmingtao1994_gif_fincrew_get_info",
    "tanmingtao1994_gif_fincrew_memory_add",
    "tanmingtao1994_gif_fincrew_memory_search",
    "tanmingtao1994_gif_fincrew_run",
]
