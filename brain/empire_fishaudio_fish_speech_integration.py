"""fish-speech integration for OKTIMAS (5906/550) — asr-speech.

Upstream : https://github.com/fishaudio/fish-speech
License  : unverified
Tier     : native-offline
Ops      : demo | asr_engine_plan | wer_budget | speech_audio_check

What OKTIMAS does with it: fish-speech (fishaudio) — ASR engine plan, WER budget and audio quality check.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5906, 'slug': 'fishaudio/fish-speech', 'name': 'fish-speech', 'license': 'unverified', 'domain': 'asr-speech', 'summary': 'fish-speech (fishaudio) — ASR engine plan, WER budget and audio quality check.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_fishaudio_fish_speech_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def fishaudio_fish_speech_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def fishaudio_fish_speech_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def fishaudio_fish_speech_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def fishaudio_fish_speech_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_fishaudio_fish_speech_available",
    "fishaudio_fish_speech_get_info",
    "fishaudio_fish_speech_memory_add",
    "fishaudio_fish_speech_memory_search",
    "fishaudio_fish_speech_run",
]
