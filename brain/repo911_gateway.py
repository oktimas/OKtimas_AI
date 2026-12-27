"""repo911 gateway — one namespaced tool that makes all 911 repos callable.

Registered in ``brain.tool_registry.TOOLS`` as ``repo911``.

Why a gateway instead of 911 separate registry entries
------------------------------------------------------
``get_tools_description()`` renders every TOOLS entry into the agent prompt.
911 extra entries (+ their params) would add ~90 KB to *every* turn. A single
namespaced gateway keeps the prompt flat while the agent can still reach every
repo by number, slug, or repo name. Per-repo Python APIs stay importable
(``brain.repo911_<n>_<slug>.py``), so nothing is lost — only the prompt is.

Contract
--------
* never raises: always returns ``{"ok": bool, ...}``
* reads of upstream content require ``approved=True`` (PermissionError surfaced
  as ``ok: False`` with a precise reason)
* no LLM/API call, no network — local clone inspection only
"""

from __future__ import annotations

from typing import Any

__all__ = ["tool_repo911", "ACTIONS"]

ACTIONS = [
    "list", "categories", "info", "probe", "catalog",
    "search", "search_all", "readme", "license", "capability", "tarball", "stats",
]


def tool_repo911(
    action: str = "list",
    repo: Any = "",
    query: str = "",
    category: str = "",
    limit: int = 40,
    approved: bool = False,
) -> dict[str, Any]:
    """Query Hassan's 911-repo library.

    action:
        list       -> compact catalog (optionally filtered by category/query)
        categories -> repo counts per category
        info       -> full record for one repo (no approval needed)
        license    -> declared + detected license for one repo
        capability -> measured capability level (runnable/index/source/metadata)
        tarball    -> full-source archive present? (root file list, no extraction)
        probe      -> what OKTIMAS can actually do locally (needs approved)
        catalog    -> parsed index entries from the repo README (needs approved)
        search     -> keyword search inside the repo README index (needs approved)
        readme     -> README head, truncated (needs approved)
        stats      -> manifest totals
    repo: number (1-911), slug, or repo name — e.g. 1, "wong2__awesome-mcp-servers"
    """
    try:
        from brain import repo911_core as core
    except Exception as exc:  # noqa: BLE001 - registry must stay usable
        return {"ok": False, "error": f"repo911 core unavailable: {exc}"}

    return core.dispatch(
        action,
        repo,
        query=query,
        category=category,
        limit=limit,
        approved=approved,
    )
