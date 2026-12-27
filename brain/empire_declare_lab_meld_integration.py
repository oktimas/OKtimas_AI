"""MELD integration for OKTIMAS (8357/550) — affect-speech.

Upstream : https://github.com/declare-lab/MELD
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | emotion_labels | dialog_features | emotion_lexicon

What OKTIMAS does with it: MELD (declare-lab) — the seven-emotion label contract with sentiment mapping, multi-party dialogue turn-taking/emotion features, and an offline lexicon+negation emotion tagger. GPL-3.0 bridge: label names only, no upstream code or data is copied.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8357, 'slug': 'declare-lab/MELD', 'name': 'MELD', 'license': 'GPL-3.0', 'domain': 'affect-speech', 'summary': 'MELD (declare-lab) — the seven-emotion label contract with sentiment mapping, multi-party dialogue turn-taking/emotion features, and an offline lexicon+negation emotion tagger. GPL-3.0 bridge: label names only, no upstream code or data is copied.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GPL-3.0 (GitHub API license.spdx_id, 2026-12-16) — bridge, no code copied, attribution kept'}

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


def is_declare_lab_meld_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def declare_lab_meld_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def declare_lab_meld_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def declare_lab_meld_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def declare_lab_meld_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_declare_lab_meld_available",
    "declare_lab_meld_get_info",
    "declare_lab_meld_memory_add",
    "declare_lab_meld_memory_search",
    "declare_lab_meld_run",
]
