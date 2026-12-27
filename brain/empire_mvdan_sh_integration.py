"""shfmt integration for OKTIMAS (772/550) — code-quality.

Upstream : https://github.com/mvdan/sh
License  : BSD-3-Clause
Tier     : native-offline
Ops      : demo | format_plan | lint_plan | complexity | dead_code | sast_scan | rule_map | type_review | taint_plan | import_order | prose_lint | spell_scan

What OKTIMAS does with it: Shell script formatter (shfmt) that normalises POSIX/bash indentation.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 772, 'slug': 'mvdan/sh', 'name': 'shfmt', 'license': 'BSD-3-Clause', 'domain': 'code-quality', 'summary': 'Shell script formatter (shfmt) that normalises POSIX/bash indentation.', 'extra_ops': ['format_plan'], 'link_status': 'unchecked', 'license_verified': True, 'license_detail': 'BSD-3-Clause (read from LICENSE)'}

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


def is_mvdan_sh_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def mvdan_sh_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def mvdan_sh_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def mvdan_sh_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def mvdan_sh_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_mvdan_sh_available",
    "mvdan_sh_get_info",
    "mvdan_sh_memory_add",
    "mvdan_sh_memory_search",
    "mvdan_sh_run",
]
