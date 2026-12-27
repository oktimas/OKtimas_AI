"""python-rtmidi integration for OKTIMAS (3671/550) — midi-music.

Upstream : https://github.com/spotlightkid/python-rtmidi
License  : MIT
Tier     : native-offline
Ops      : demo | midi_plan | midi_check | midi_device_matrix

What OKTIMAS does with it: Python-rtmidi (spotlightkid) — MIDI port/clock plans, stream checks and backend matrices.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3671, 'slug': 'spotlightkid/python-rtmidi', 'name': 'python-rtmidi', 'license': 'MIT', 'domain': 'midi-music', 'summary': 'Python-rtmidi (spotlightkid) — MIDI port/clock plans, stream checks and backend matrices.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE.md)'}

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


def is_spotlightkid_python_rtmidi_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def spotlightkid_python_rtmidi_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def spotlightkid_python_rtmidi_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def spotlightkid_python_rtmidi_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def spotlightkid_python_rtmidi_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_spotlightkid_python_rtmidi_available",
    "spotlightkid_python_rtmidi_get_info",
    "spotlightkid_python_rtmidi_memory_add",
    "spotlightkid_python_rtmidi_memory_search",
    "spotlightkid_python_rtmidi_run",
]
