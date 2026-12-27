"""Montreal Forced Aligner integration for OKTIMAS (1470/550) — voice-stack.

Upstream : https://github.com/MontrealCorpusTools/Montreal-Forced-Aligner
License  : MIT
Tier     : native-offline
Ops      : demo | alignment_plan_speech | voice_asr_plan | voice_tts_plan | wakeword_plan | voice_assistant_plan

What OKTIMAS does with it: Produces word and phone timestamps from audio plus transcript.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1470, 'slug': 'MontrealCorpusTools/Montreal-Forced-Aligner', 'name': 'Montreal Forced Aligner', 'license': 'MIT', 'domain': 'voice-stack', 'summary': 'Produces word and phone timestamps from audio plus transcript.', 'extra_ops': ['alignment_plan_speech'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_montrealcorpustools_montreal_forced_aligner_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def montrealcorpustools_montreal_forced_aligner_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def montrealcorpustools_montreal_forced_aligner_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def montrealcorpustools_montreal_forced_aligner_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def montrealcorpustools_montreal_forced_aligner_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_montrealcorpustools_montreal_forced_aligner_available",
    "montrealcorpustools_montreal_forced_aligner_get_info",
    "montrealcorpustools_montreal_forced_aligner_memory_add",
    "montrealcorpustools_montreal_forced_aligner_memory_search",
    "montrealcorpustools_montreal_forced_aligner_run",
]
