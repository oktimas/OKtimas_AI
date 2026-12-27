"""OpenBBTerminal integration for OKTIMAS (522/8965) — fintech.

Upstream : https://github.com/OpenBB-finance/OpenBBTerminal
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | ledger_plan | payment_check | settlement_budget

What OKTIMAS does with it: OpenBBTerminal (OpenBB-finance) — money-flow integration plans, ledger/payment checks and settlement budgets.

House implementation only.  The op algorithms are written from the upstream
README / paper / public API contract in the shared impl modules; no upstream
source is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'OpenBB-finance/OpenBBTerminal', 'name': 'OpenBBTerminal', 'license': 'Apache-2.0', 'domain': 'fintech', 'summary': 'OpenBBTerminal (OpenBB-finance) — money-flow integration plans, ledger/payment checks and settlement budgets.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)', 'link_status': 'ok', 'user_num': 522, 'list_id': '650', 'source': 'user list 650 (2026-12-10)', 'flag': '', 'num': 4694, 'github_full_name': 'openbq-org/OpenBB', 'github_stars': 76227, 'github_language': 'Python', 'size_kb': 2440424, 'license_source': 'file', 'url': 'https://github.com/OpenBB-finance/OpenBBTerminal'}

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
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
    "github_full_name": SPEC.get("github_full_name", ""),
    "github_stars": SPEC.get("github_stars", 0),
    "github_language": SPEC.get("github_language", ""),
}


def is_openbb_finance_openbbterminal_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def openbb_finance_openbbterminal_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def openbb_finance_openbbterminal_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def openbb_finance_openbbterminal_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def openbb_finance_openbbterminal_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_openbb_finance_openbbterminal_available",
    "openbb_finance_openbbterminal_get_info",
    "openbb_finance_openbbterminal_memory_add",
    "openbb_finance_openbbterminal_memory_search",
    "openbb_finance_openbbterminal_run",
]
