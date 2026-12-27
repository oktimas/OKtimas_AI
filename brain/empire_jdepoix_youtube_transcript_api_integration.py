"""youtube-transcript-api integration for OKTIMAS (875/550) — social-capture.

Upstream : https://github.com/jdepoix/youtube-transcript-api
License  : MIT
Tier     : native-offline
Ops      : demo | transcript_plan | media_plan | profile_export_plan | social_search_plan

What OKTIMAS does with it: Fetch YouTube transcripts and subtitles without an API key.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 875, 'slug': 'jdepoix/youtube-transcript-api', 'name': 'youtube-transcript-api', 'license': 'MIT', 'domain': 'social-capture', 'summary': 'Fetch YouTube transcripts and subtitles without an API key.', 'extra_ops': ['transcript_plan'], 'link_status': 'unchecked', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_jdepoix_youtube_transcript_api_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def jdepoix_youtube_transcript_api_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def jdepoix_youtube_transcript_api_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def jdepoix_youtube_transcript_api_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def jdepoix_youtube_transcript_api_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_jdepoix_youtube_transcript_api_available",
    "jdepoix_youtube_transcript_api_get_info",
    "jdepoix_youtube_transcript_api_memory_add",
    "jdepoix_youtube_transcript_api_memory_search",
    "jdepoix_youtube_transcript_api_run",
]
