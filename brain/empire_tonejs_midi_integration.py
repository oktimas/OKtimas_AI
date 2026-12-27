"""Midi integration for OKTIMAS (4908/550) — daw-audio.

Upstream : https://github.com/Tonejs/Midi
License  : MIT
Tier     : native-offline
Ops      : demo | session_plan | latency_budget | plugin_check

What OKTIMAS does with it: Midi (Tonejs) — session routing plans, latency budgets and plugin compatibility checks.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4908, 'slug': 'Tonejs/Midi', 'name': 'Midi', 'license': 'MIT', 'domain': 'daw-audio', 'summary': 'Midi (Tonejs) — session routing plans, latency budgets and plugin compatibility checks.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE.md)'}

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


def is_tonejs_midi_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def tonejs_midi_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def tonejs_midi_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def tonejs_midi_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def tonejs_midi_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_tonejs_midi_available",
    "tonejs_midi_get_info",
    "tonejs_midi_memory_add",
    "tonejs_midi_memory_search",
    "tonejs_midi_run",
]
