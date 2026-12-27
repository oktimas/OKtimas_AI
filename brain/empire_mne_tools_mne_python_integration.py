"""MNE-Python integration for OKTIMAS (577/550) — neuro-symbolic.

Upstream : https://github.com/mne-tools/mne-python
License  : BSD-3-Clause
Tier     : native-offline
Ops      : demo | plan | score | episode_stats | compress

What OKTIMAS does with it: MNE-Python - EEG/MEG analysis: OKTIMAS gets signal planning, scoring and compression for brain data with memory.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 577, 'slug': 'mne-tools/mne-python', 'name': 'MNE-Python', 'license': 'BSD-3-Clause', 'domain': 'neuro-symbolic', 'summary': 'MNE-Python - EEG/MEG analysis: OKTIMAS gets signal planning, scoring and compression for brain data with memory.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'BSD-3-Clause (read from LICENSE.txt)'}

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


def is_mne_tools_mne_python_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def mne_tools_mne_python_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def mne_tools_mne_python_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def mne_tools_mne_python_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def mne_tools_mne_python_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_mne_tools_mne_python_available",
    "mne_tools_mne_python_get_info",
    "mne_tools_mne_python_memory_add",
    "mne_tools_mne_python_memory_search",
    "mne_tools_mne_python_run",
]
