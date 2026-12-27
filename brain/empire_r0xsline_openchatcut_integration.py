"""OpenChatCut integration for OKTIMAS (3043/550) — video-editing.

Upstream : https://github.com/0xsline/OpenChatCut
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | action_plan | edit_plan | render_budget | timeline_check

What OKTIMAS does with it: Open-source local-first conversational AI video editor.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3043, 'slug': '0xsline/OpenChatCut', 'name': 'OpenChatCut', 'license': 'AGPL-3.0', 'domain': 'video-editing', 'summary': 'Open-source local-first conversational AI video editor.', 'extra_ops': ['action_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GNU Affero General Public License v3.0'}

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


def is_r0xsline_openchatcut_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def r0xsline_openchatcut_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def r0xsline_openchatcut_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def r0xsline_openchatcut_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def r0xsline_openchatcut_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_r0xsline_openchatcut_available",
    "r0xsline_openchatcut_get_info",
    "r0xsline_openchatcut_memory_add",
    "r0xsline_openchatcut_memory_search",
    "r0xsline_openchatcut_run",
]
