"""Offline health checks for the tool registry.

brain.tool_registry is imported lazily inside functions. Importing this module
alone never touches the registry, so it stays cheap and side-effect free.
No network access, no secrets in output.
"""
from __future__ import annotations

import html
import importlib
import inspect
from collections import defaultdict
from typing import Any

_REGISTRY_MODULE = "brain.tool_registry"

_FIX_HINTS = {
    "missing_callable": (
        "Restore the tool module from the last good snapshot, or add a "
        "callable 'func'/'fn' to its registry entry."
    ),
    "signature_error": (
        "Repair the tool signature (explicit parameters, functools.wraps), "
        "or restore the module from a snapshot."
    ),
    "missing_entry": (
        "Remove the stale registry entry, or restore the missing tool module "
        "from a snapshot."
    ),
    "registry_error": (
        "Restore brain/tool_registry.py from a snapshot and retry."
    ),
}


def _fix_hint(reason: str) -> str:
    """Map a reason token to a deterministic, safe repair suggestion."""
    if reason in _FIX_HINTS:
        return _FIX_HINTS[reason]
    if reason.startswith("entry_error"):
        return _FIX_HINTS["missing_entry"]
    if reason.startswith("inspection_error"):
        return _FIX_HINTS["signature_error"]
    if reason.startswith("registry_error"):
        return _FIX_HINTS["registry_error"]
    return (
        "Restore the tool module from a snapshot, repair its signature, or "
        "remove the stale registry entry."
    )


def _registry_tools() -> tuple[dict[str, Any] | None, str | None]:
    """Return the registry TOOLS dict, or a short error token."""
    try:
        module = importlib.import_module(_REGISTRY_MODULE)
        tools = getattr(module, "TOOLS", None)
    except Exception as exc:  # a broken registry must not abort reporting
        return None, type(exc).__name__
    if not isinstance(tools, dict):
        return None, "invalid_TOOLS"
    return tools, None


def _unwrap(entry: Any) -> tuple[Any | None, str | None]:
    """Find the callable inside a registry entry (dict or direct callable)."""
    if isinstance(entry, dict):
        for key in ("func", "fn", "callable"):
            try:
                func = entry[key]
            except KeyError:
                continue
            except Exception as exc:
                return None, f"entry_error({type(exc).__name__})"
            if func is not None:
                return func, None
        return None, "missing_callable"
    return entry, None


def _broken_row(name: str, reason: str) -> dict[str, str]:
    """Build one broken-tool row; exception messages are never included."""
    return {"name": name, "reason": reason, "fix_hint": _fix_hint(reason)}


def collect_status(limit: int | None = None) -> dict[str, Any]:
    """Inspect registry tools without calling them.

    ``total`` is the registry size; ``checked`` is how many were inspected
    (limited by ``limit``). Every per-tool exception is contained.
    """
    tools, error = _registry_tools()
    if tools is None:
        row = _broken_row("<tool_registry>", f"registry_error({error})")
        return {
            "ok": True,
            "total": 0,
            "healthy": 0,
            "broken": [row],
            "checked": 0,
        }

    try:
        names = sorted(str(key) for key in tools)
    except Exception as exc:
        row = _broken_row("<tool_registry>", f"registry_error({type(exc).__name__})")
        return {
            "ok": True,
            "total": 0,
            "healthy": 0,
            "broken": [row],
            "checked": 0,
        }

    total = len(names)
    if limit is not None:
        try:
            limit = max(0, int(limit))
        except (TypeError, ValueError):
            limit = None
    selected = names if limit is None else names[:limit]

    healthy = 0
    broken: list[dict[str, str]] = []
    for name in selected:
        reason: str | None
        try:
            entry = tools[name]
            func, unwrap_error = _unwrap(entry)
            if unwrap_error is not None:
                reason = unwrap_error
            elif not callable(func):
                reason = "missing_callable"
            else:
                inspect.signature(func)
                reason = None
        except Exception as exc:
            # Only the exception type is exposed: messages may contain secrets.
            reason = f"inspection_error({type(exc).__name__})"

        if reason is None:
            healthy += 1
        else:
            broken.append(_broken_row(name, reason))

    broken.sort(key=lambda row: (row["name"], row["reason"]))
    return {
        "ok": True,
        "total": total,
        "healthy": healthy,
        "broken": broken,
        "checked": len(selected),
    }


def render_html(status: dict[str, Any]) -> str:
    """Render an escaped HTML table with counts and broken-tool rows."""
    esc = html.escape

    def as_int(value: Any) -> int:
        try:
            return int(value)
        except (TypeError, ValueError):
            return 0

    rows = [
        "<table>",
        "<tr><th>metric</th><th>value</th></tr>",
        f"<tr><td>total</td><td>{as_int(status.get('total'))}</td></tr>",
        f"<tr><td>healthy</td><td>{as_int(status.get('healthy'))}</td></tr>",
        f"<tr><td>broken</td><td>{as_int(status.get('checked')) - as_int(status.get('healthy'))}</td></tr>",
        f"<tr><td>checked</td><td>{as_int(status.get('checked'))}</td></tr>",
        "<tr><th>name</th><th>reason</th><th>fix_hint</th></tr>",
    ]
    broken = status.get("broken", [])
    if isinstance(broken, list):
        for item in broken:
            if not isinstance(item, dict):
                continue
            cells = [esc(str(item.get(key, ""))) for key in ("name", "reason", "fix_hint")]
            rows.append("<tr><td>{}</td><td>{}</td><td>{}</td></tr>".format(*cells))
    rows.append("</table>")
    return "\n".join(rows)


def fix_loop(status: dict[str, Any]) -> dict[str, Any]:
    """Group broken tools by reason and propose deterministic actions.

    This is advisory only: nothing is imported, moved or modified here.
    """
    grouped: dict[str, list[str]] = defaultdict(list)
    broken = status.get("broken", [])
    if isinstance(broken, list):
        for item in broken:
            if not isinstance(item, dict):
                continue
            reason = str(item.get("reason", "unknown"))
            name = str(item.get("name", "<unknown>"))
            grouped[reason].append(name)

    groups: list[dict[str, Any]] = []
    actions: list[str] = []
    for reason in sorted(grouped):
        names = sorted(set(grouped[reason]))
        action = _fix_hint(reason)
        groups.append(
            {"reason": reason, "count": len(names), "tools": names, "action": action}
        )
        if action not in actions:
            actions.append(action)

    return {
        "ok": True,
        "broken": sum(group["count"] for group in groups),
        "groups": groups,
        "actions": actions,
    }
