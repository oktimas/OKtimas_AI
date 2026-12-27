"""Nb3 Pixel Character Craft integration for OKTIMAS (3830/550) — rl-environment.

Upstream : https://github.com/cayden970207/nb3-pixel-character-craft
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | episode_stats | compare | rollout

What OKTIMAS does with it: Open-source Nano Banana 3 Agent Skill for true-pixel 2D game character sprites: 12 studio Style Starters + 100% CC0 2-Bone IK 8-dir Isometric & 4-dir Top-Down mannequins + lossless grid extractor & auto-mirror sheet assembler.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3830, 'slug': 'cayden970207/nb3-pixel-character-craft', 'name': 'Nb3 Pixel Character Craft', 'license': 'NOASSERTION', 'domain': 'rl-environment', 'summary': 'Open-source Nano Banana 3 Agent Skill for true-pixel 2D game character sprites: 12 studio Style Starters + 100% CC0 2-Bone IK 8-dir Isometric & 4-dir Top-Down mannequins + lossless grid extractor & auto-mirror sheet assembler.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_cayden970207_nb3_pixel_character_craft_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def cayden970207_nb3_pixel_character_craft_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def cayden970207_nb3_pixel_character_craft_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def cayden970207_nb3_pixel_character_craft_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def cayden970207_nb3_pixel_character_craft_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_cayden970207_nb3_pixel_character_craft_available",
    "cayden970207_nb3_pixel_character_craft_get_info",
    "cayden970207_nb3_pixel_character_craft_memory_add",
    "cayden970207_nb3_pixel_character_craft_memory_search",
    "cayden970207_nb3_pixel_character_craft_run",
]
