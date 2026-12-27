"""remotion integration for OKTIMAS (6115/550) — video.

Upstream : https://github.com/remotion-dev/remotion
License  : MIT
Tier     : native-offline
Ops      : demo | transcode_plan | scene_split | render_plan

What OKTIMAS does with it: Remotion (remotion-dev) — video pipeline plans, codec checks and render budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6115, 'slug': 'remotion-dev/remotion', 'name': 'remotion', 'license': 'MIT', 'domain': 'video', 'summary': 'Remotion (remotion-dev) — video pipeline plans, codec checks and render budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE.md)'}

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


def is_remotion_dev_remotion_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def remotion_dev_remotion_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def remotion_dev_remotion_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def remotion_dev_remotion_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def remotion_dev_remotion_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_remotion_dev_remotion_available",
    "remotion_dev_remotion_get_info",
    "remotion_dev_remotion_memory_add",
    "remotion_dev_remotion_memory_search",
    "remotion_dev_remotion_run",
]
