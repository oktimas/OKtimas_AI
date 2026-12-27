"""NeMo-speech-data-processor integration for OKTIMAS (5911/550) — voice-stack.

Upstream : https://github.com/NVIDIA/NeMo-speech-data-processor
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | voice_asr_plan | voice_tts_plan | wakeword_plan | voice_assistant_plan | alignment_plan_speech

What OKTIMAS does with it: NeMo-speech-data-processor (NVIDIA) — voice pipeline plans, latency budgets and audio precondition checks.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5911, 'slug': 'NVIDIA/NeMo-speech-data-processor', 'name': 'NeMo-speech-data-processor', 'license': 'Apache-2.0', 'domain': 'voice-stack', 'summary': 'NeMo-speech-data-processor (NVIDIA) — voice pipeline plans, latency budgets and audio precondition checks.', 'link_status': 'unchecked', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_nvidia_nemo_speech_data_processor_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def nvidia_nemo_speech_data_processor_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def nvidia_nemo_speech_data_processor_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def nvidia_nemo_speech_data_processor_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def nvidia_nemo_speech_data_processor_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_nvidia_nemo_speech_data_processor_available",
    "nvidia_nemo_speech_data_processor_get_info",
    "nvidia_nemo_speech_data_processor_memory_add",
    "nvidia_nemo_speech_data_processor_memory_search",
    "nvidia_nemo_speech_data_processor_run",
]
