"""Muesli integration for OKTIMAS (453 · Muesli-HQ/muesli) — asr-speech.

Upstream : https://github.com/Muesli-HQ/muesli
License  : MIT
Tier     : native-offline
Ops      : demo | asr_engine_plan | wer_budget | speech_audio_check

What OKTIMAS does with it: Muesli: agent-native private meeting transcription + dictation for macOS (Granola + WisprFlow + Littlebird/Screenpipe alternative) — ASR engine plans, WER budgets and audio checks.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'Muesli-HQ/muesli', 'name': 'Muesli', 'license': 'MIT', 'domain': 'asr-speech', 'summary': 'Muesli: agent-native private meeting transcription + dictation for macOS (Granola + WisprFlow + Littlebird/Screenpipe alternative) — ASR engine plans, WER budgets and audio checks.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 453, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/Muesli-HQ/muesli', 'stars': 1773, 'language': 'Swift', 'size_kb': 81098, 'default_branch': 'main', 'pushed_at': '2026-12-20T10:11:54Z', 'archived': False, 'w2': True, 'num': 10774}

SLUG = SPEC["slug"]
SLUG_ID = _er.slug_of(SPEC)
INFO = {
    "name": SPEC["name"],
    "slug": SLUG,
    "url": SPEC.get("url", ""),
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
    "stars": SPEC.get("stars", 0),
    "language": SPEC.get("language", ""),
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_muesli_hq_muesli_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def muesli_hq_muesli_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def muesli_hq_muesli_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def muesli_hq_muesli_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def muesli_hq_muesli_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_muesli_hq_muesli_available", "muesli_hq_muesli_get_info",
    "muesli_hq_muesli_memory_add", "muesli_hq_muesli_memory_search", "muesli_hq_muesli_run",
]
