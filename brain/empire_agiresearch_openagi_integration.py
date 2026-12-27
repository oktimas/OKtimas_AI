"""OpenAGI integration for OKTIMAS (279/550) — agent-architecture.

Upstream : https://github.com/agiresearch/OpenAGI
License  : MIT
Tier     : native-offline
Ops      : demo | team_select | tool_place | plan | score | vote | reflect | compress

What OKTIMAS does with it: task-solving with tool models; OKTIMAS gets tool-selection ops.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 279, 'slug': 'agiresearch/OpenAGI', 'name': 'OpenAGI', 'license': 'MIT', 'domain': 'agent-architecture', 'summary': 'task-solving with tool models; OKTIMAS gets tool-selection ops.', 'extra_ops': ['team_select', 'tool_place', 'plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_agiresearch_openagi_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def agiresearch_openagi_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def agiresearch_openagi_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def agiresearch_openagi_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def agiresearch_openagi_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_agiresearch_openagi_available",
    "agiresearch_openagi_get_info",
    "agiresearch_openagi_memory_add",
    "agiresearch_openagi_memory_search",
    "agiresearch_openagi_run",
]
