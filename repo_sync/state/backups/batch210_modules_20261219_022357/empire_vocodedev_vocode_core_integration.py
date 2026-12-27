"""vocode-core integration for OKTIMAS (112/18) — voice-stack.

Upstream : https://github.com/vocodedev/vocode-core
License  : MIT [read from the upstream LICENSE file]
Tier     : native-offline
Ops      : demo | voice_asr_plan | voice_tts_plan | wakeword_plan | voice_assistant_plan | alignment_plan_speech

What OKTIMAS does with it: vocode-core — real-time voice agent framework (telephony, STT/TTS streaming): ASR plan, TTS plan, wakeword plan and assistant latency plan.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engines (brain/empire_engines.py);
no upstream source is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8962, 'slug': 'vocodedev/vocode-core', 'name': 'vocode-core', 'license': 'MIT', 'domain': 'voice-stack', 'summary': 'vocode-core — real-time voice agent framework (telephony, STT/TTS streaming): ASR plan, TTS plan, wakeword plan and assistant latency plan.', 'extra_ops': [], 'link_status': 'ok', 'license_verified': True, 'license_source': 'file', 'license_detail': 'MIT (read from LICENSE)', 'license_evidence': 'https://raw.githubusercontent.com/vocodedev/vocode-core/HEAD/LICENSE', 'user_num': 112, 'list_id': '210', 'source': 'user list 210 (2026-12-16)', 'flag': '', 'resolution': 'direct', 'url': 'https://github.com/vocodedev/vocode-core'}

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
    "license_source": SPEC.get("license_source", "none"),
    "license_evidence": SPEC.get("license_evidence", ""),
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_vocodedev_vocode_core_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def vocodedev_vocode_core_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def vocodedev_vocode_core_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def vocodedev_vocode_core_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def vocodedev_vocode_core_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_vocodedev_vocode_core_available",
    "vocodedev_vocode_core_get_info",
    "vocodedev_vocode_core_memory_add",
    "vocodedev_vocode_core_memory_search",
    "vocodedev_vocode_core_run",
]
