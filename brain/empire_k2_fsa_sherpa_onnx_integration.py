"""sherpa-onnx integration for OKTIMAS (6325/550) — asr-speech.

Upstream : https://github.com/k2-fsa/sherpa-onnx
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | asr_engine_plan | wer_budget | speech_audio_check

What OKTIMAS does with it: sherpa-onnx (k2-fsa) — ASR engine plan, WER budget and audio quality check.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6325, 'slug': 'k2-fsa/sherpa-onnx', 'name': 'sherpa-onnx', 'license': 'Apache-2.0', 'domain': 'asr-speech', 'summary': 'sherpa-onnx (k2-fsa) — ASR engine plan, WER budget and audio quality check.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_k2_fsa_sherpa_onnx_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def k2_fsa_sherpa_onnx_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def k2_fsa_sherpa_onnx_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def k2_fsa_sherpa_onnx_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def k2_fsa_sherpa_onnx_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_k2_fsa_sherpa_onnx_available",
    "k2_fsa_sherpa_onnx_get_info",
    "k2_fsa_sherpa_onnx_memory_add",
    "k2_fsa_sherpa_onnx_memory_search",
    "k2_fsa_sherpa_onnx_run",
]
