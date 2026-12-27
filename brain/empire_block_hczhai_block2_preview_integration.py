"""block2-preview integration for OKTIMAS (3770/550) — quantum-manybody.

Upstream : https://github.com/block-hczhai/block2-preview
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | manybody_plan | bond_budget | manybody_check

What OKTIMAS does with it: Block2-preview (block-hczhai) — many-body calculation plans, bond-dimension budgets and model checks.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3770, 'slug': 'block-hczhai/block2-preview', 'name': 'block2-preview', 'license': 'GPL-3.0', 'domain': 'quantum-manybody', 'summary': 'Block2-preview (block-hczhai) — many-body calculation plans, bond-dimension budgets and model checks.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GPL-3.0 (read from LICENSE)'}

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


def is_block_hczhai_block2_preview_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def block_hczhai_block2_preview_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def block_hczhai_block2_preview_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def block_hczhai_block2_preview_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def block_hczhai_block2_preview_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_block_hczhai_block2_preview_available",
    "block_hczhai_block2_preview_get_info",
    "block_hczhai_block2_preview_memory_add",
    "block_hczhai_block2_preview_memory_search",
    "block_hczhai_block2_preview_run",
]
