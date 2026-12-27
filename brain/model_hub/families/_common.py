"""Shared argument helpers for family adapters."""
from __future__ import annotations

import json
from typing import Any, Mapping, Sequence


def as_json(value: Any, default: Any = None) -> Any:
    if value is None or value == "":
        return default
    if isinstance(value, (dict, list)):
        return value
    if isinstance(value, str):
        try:
            return json.loads(value)
        except json.JSONDecodeError as exc:
            raise ValueError("invalid JSON argument: %s" % exc) from exc
    return value


def as_messages(value: Any) -> list[dict[str, Any]]:
    data = as_json(value, None)
    if data is None:
        raise ValueError("messages are required (JSON list or list)")
    if not isinstance(data, list) or not data:
        raise ValueError("messages must be a non-empty list")
    out = []
    for item in data:
        if not isinstance(item, Mapping) or "role" not in item:
            raise ValueError("each message needs a role")
        out.append(dict(item))
    return out


def as_tools(value: Any) -> list[dict[str, Any]]:
    data = as_json(value, [])
    if data is None:
        return []
    if not isinstance(data, list):
        raise ValueError("tools must be a JSON list")
    return [dict(t) for t in data if isinstance(t, Mapping)]


def text_of(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    return json.dumps(value, ensure_ascii=False)


def ok(**kwargs: Any) -> dict[str, Any]:
    data = {"ok": True}
    data.update(kwargs)
    return data


def fail(error: Any, **kwargs: Any) -> dict[str, Any]:
    data = {"ok": False, "error": str(error)}
    data.update(kwargs)
    return data
