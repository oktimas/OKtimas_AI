"""Minecraft Numen integration for OKTIMAS (3841/550) — rl-environment.

Upstream : https://github.com/Dwinovo/minecraft-numen
License  : LGPL-3.0
Tier     : native-offline
Ops      : demo | episode_stats | compare | rollout

What OKTIMAS does with it: Numen is your personal agent in Minecraft. It lives in the game as a mod, continually explores the Minecraft world, makes its own decisions, and takes action to get tasks done.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3841, 'slug': 'Dwinovo/minecraft-numen', 'name': 'Minecraft Numen', 'license': 'LGPL-3.0', 'domain': 'rl-environment', 'summary': 'Numen is your personal agent in Minecraft. It lives in the game as a mod, continually explores the Minecraft world, makes its own decisions, and takes action to get tasks done.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GNU Lesser General Public License v3.0'}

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


def is_dwinovo_minecraft_numen_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def dwinovo_minecraft_numen_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def dwinovo_minecraft_numen_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def dwinovo_minecraft_numen_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def dwinovo_minecraft_numen_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_dwinovo_minecraft_numen_available",
    "dwinovo_minecraft_numen_get_info",
    "dwinovo_minecraft_numen_memory_add",
    "dwinovo_minecraft_numen_memory_search",
    "dwinovo_minecraft_numen_run",
]
