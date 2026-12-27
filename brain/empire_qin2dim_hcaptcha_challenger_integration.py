"""hcaptcha-challenger integration for OKTIMAS (366/463) — browser-automation.

Upstream : https://github.com/QIN2DIM/hcaptcha-challenger
License  : GPL-3.0 (unverified — see license_detail)
Tier     : native-offline
Ops      : demo | automation_plan | stealth_check | session_budget

What OKTIMAS does with it: hcaptcha-challenger (QIN2DIM) — browser flow plan, selector/permission check and step budget.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared impl module; no upstream source is
copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 10122, 'slug': 'QIN2DIM/hcaptcha-challenger', 'name': 'hcaptcha-challenger', 'license': 'GPL-3.0', 'domain': 'browser-automation', 'summary': 'hcaptcha-challenger (QIN2DIM) — browser flow plan, selector/permission check and step budget.', 'extra_ops': [], 'link_status': 'ok', 'license_verified': False, 'license_source': 'api-metadata', 'license_detail': '', 'user_num': 366, 'list_id': '650n', 'source': 'user list 650n (2026-12-19)', 'flag': '', 'resolution': 'direct', 'url': 'https://github.com/QIN2DIM/hcaptcha-challenger'}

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
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_qin2dim_hcaptcha_challenger_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def qin2dim_hcaptcha_challenger_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def qin2dim_hcaptcha_challenger_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def qin2dim_hcaptcha_challenger_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def qin2dim_hcaptcha_challenger_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_qin2dim_hcaptcha_challenger_available",
    "qin2dim_hcaptcha_challenger_get_info",
    "qin2dim_hcaptcha_challenger_memory_add",
    "qin2dim_hcaptcha_challenger_memory_search",
    "qin2dim_hcaptcha_challenger_run",
]
