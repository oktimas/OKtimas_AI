"""Heard integration for OKTIMAS (245 · heardlabs/heard) — voice-stack.

Upstream : https://github.com/heardlabs/heard
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | voice_asr_plan | voice_tts_plan | wakeword_plan | voice_assistant_plan | alignment_plan_speech

What OKTIMAS does with it: Open-source (Apache 2.0) voice tool for Claude Code and Codex on macOS that reads your coding agent's progress aloud as spoken notifications. The voice runs locally with Kokoro, no account… — voice ASR/TTS plans, wakeword checks and latency budgets.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'heardlabs/heard', 'name': 'Heard', 'license': 'Apache-2.0', 'domain': 'voice-stack', 'summary': "Open-source (Apache 2.0) voice tool for Claude Code and Codex on macOS that reads your coding agent's progress aloud as spoken notifications. The voice runs locally with Kokoro, no account… — voice ASR/TTS plans, wakeword checks and latency budgets.", 'extra_ops': [], 'license_verified': True, 'license_detail': 'Apache License 2.0', 'link_status': 'ok', 'user_num': 245, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/heardlabs/heard', 'stars': 2270, 'language': 'Python', 'size_kb': 3330, 'default_branch': 'main', 'pushed_at': '2026-12-13T15:48:37Z', 'archived': False, 'w2': True, 'num': 10576}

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


def is_heardlabs_heard_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def heardlabs_heard_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def heardlabs_heard_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def heardlabs_heard_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def heardlabs_heard_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_heardlabs_heard_available", "heardlabs_heard_get_info",
    "heardlabs_heard_memory_add", "heardlabs_heard_memory_search", "heardlabs_heard_run",
]
