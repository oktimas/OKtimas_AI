"""Autopilot Jobhunt integration for OKTIMAS (4679/550) — inference-serving.

Upstream : https://github.com/tarunlnmiit/autopilot-jobhunt
License  : MIT
Tier     : native-offline
Ops      : demo | capacity | quant_plan | config_review

What OKTIMAS does with it: AI job agent: scans 130+ careers pages nightly, scores every role against your resume with an LLM (0–100), alerts you on Telegram, and drafts tailored cover letters + resumes. Free & open source.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4679, 'slug': 'tarunlnmiit/autopilot-jobhunt', 'name': 'Autopilot Jobhunt', 'license': 'MIT', 'domain': 'inference-serving', 'summary': 'AI job agent: scans 130+ careers pages nightly, scores every role against your resume with an LLM (0–100), alerts you on Telegram, and drafts tailored cover letters + resumes. Free & open source.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_tarunlnmiit_autopilot_jobhunt_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def tarunlnmiit_autopilot_jobhunt_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def tarunlnmiit_autopilot_jobhunt_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def tarunlnmiit_autopilot_jobhunt_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def tarunlnmiit_autopilot_jobhunt_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_tarunlnmiit_autopilot_jobhunt_available",
    "tarunlnmiit_autopilot_jobhunt_get_info",
    "tarunlnmiit_autopilot_jobhunt_memory_add",
    "tarunlnmiit_autopilot_jobhunt_memory_search",
    "tarunlnmiit_autopilot_jobhunt_run",
]
