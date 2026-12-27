"""audiocraft integration for OKTIMAS (88/18) — audio.

Upstream : https://github.com/facebookresearch/audiocraft
License  : MIT [read from the upstream LICENSE file]
Tier     : native-offline
Ops      : demo | audio_features | stem_plan | tts_plan | asr_plan

What OKTIMAS does with it: audiocraft — MusicGen / AudioGen music and sound generation: audio features, stem plan and TTS/ASR plan for generated audio assets.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engines (brain/empire_engines.py);
no upstream source is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8958, 'slug': 'facebookresearch/audiocraft', 'name': 'audiocraft', 'license': 'MIT', 'domain': 'audio', 'summary': 'audiocraft — MusicGen / AudioGen music and sound generation: audio features, stem plan and TTS/ASR plan for generated audio assets.', 'extra_ops': [], 'link_status': 'ok', 'license_verified': True, 'license_source': 'file', 'license_detail': 'MIT (read from LICENSE)', 'license_evidence': 'https://raw.githubusercontent.com/facebookresearch/audiocraft/HEAD/LICENSE', 'user_num': 88, 'list_id': '210', 'source': 'user list 210 (2026-12-16)', 'flag': '', 'resolution': 'direct', 'url': 'https://github.com/facebookresearch/audiocraft'}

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


def is_facebookresearch_audiocraft_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def facebookresearch_audiocraft_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def facebookresearch_audiocraft_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def facebookresearch_audiocraft_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def facebookresearch_audiocraft_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_facebookresearch_audiocraft_available",
    "facebookresearch_audiocraft_get_info",
    "facebookresearch_audiocraft_memory_add",
    "facebookresearch_audiocraft_memory_search",
    "facebookresearch_audiocraft_run",
]
