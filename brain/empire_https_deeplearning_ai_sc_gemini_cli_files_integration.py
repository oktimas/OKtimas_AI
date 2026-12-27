"""Sc Gemini CLI Files integration for OKTIMAS (6197/550) — prompt-optimization.

Upstream : https://github.com/https-deeplearning-ai/sc-gemini-cli-files
License  : unverified
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: Code, prompts, and resources for Gemini CLI: Code & Create with an Open-Source Agent.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6197, 'slug': 'https-deeplearning-ai/sc-gemini-cli-files', 'name': 'Sc Gemini CLI Files', 'license': 'unverified', 'domain': 'prompt-optimization', 'summary': 'Code, prompts, and resources for Gemini CLI: Code & Create with an Open-Source Agent.', 'link_status': 'ok', 'license_verified': False, 'license_detail': ''}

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


def is_https_deeplearning_ai_sc_gemini_cli_files_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def https_deeplearning_ai_sc_gemini_cli_files_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def https_deeplearning_ai_sc_gemini_cli_files_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def https_deeplearning_ai_sc_gemini_cli_files_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def https_deeplearning_ai_sc_gemini_cli_files_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_https_deeplearning_ai_sc_gemini_cli_files_available",
    "https_deeplearning_ai_sc_gemini_cli_files_get_info",
    "https_deeplearning_ai_sc_gemini_cli_files_memory_add",
    "https_deeplearning_ai_sc_gemini_cli_files_memory_search",
    "https_deeplearning_ai_sc_gemini_cli_files_run",
]
