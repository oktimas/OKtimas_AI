# -*- coding: utf-8 -*-
"""WakaTime stats -> summary + Markdown card (clean-room).

Kyun
    #22 waka-readme aur #23 waka-box dono "WakaTime stats ko README card me
    badal do" wale tools hain. Un ka asli kaam = API payload ko aggregate karke
    table/graph banana. Wo logic yahan ek jagah hai (duplicate code nahi), aur
    OKTIMAS ise offline chala sakta hai — payload pehle se ho to koi network
    nahi.

Koi upstream code copy nahi: sirf public API payload ka shape parse hota hai
(WakaTime `/users/current/stats/{range}` aur `/summaries` ka documented JSON).
"""
from __future__ import annotations

from typing import Any, Dict, Iterable, List, Tuple

MAX_ROWS = 12


def _seconds(value: Any) -> float:
    try:
        return float(value or 0)
    except (TypeError, ValueError):
        return 0.0


def _fmt(seconds: float) -> str:
    seconds = int(round(seconds))
    hours, rem = divmod(seconds, 3600)
    minutes = rem // 60
    if hours:
        return "%dh %02dm" % (hours, minutes)
    return "%dm" % minutes


def summarize(payload: Any, limit: int = MAX_ROWS) -> Dict[str, Any]:
    """WakaTime stats/summaries payload -> ranked rows (deterministic)."""
    limit = max(1, min(int(limit or MAX_ROWS), 50))
    rows: List[Tuple[str, float]] = []
    total = 0.0
    source = "unknown"

    if isinstance(payload, list):
        # summaries: list of {grand_total: {...}, languages: [...]}
        source = "summaries"
        agg: Dict[str, float] = {}
        for day in payload:
            if not isinstance(day, dict):
                continue
            for item in day.get("languages") or []:
                if isinstance(item, dict):
                    name = str(item.get("name") or "?")
                    agg[name] = agg.get(name, 0.0) + _seconds(item.get("total_seconds"))
            total += _seconds((day.get("grand_total") or {}).get("total_seconds"))
        rows = list(agg.items())
    elif isinstance(payload, dict):
        data = payload.get("data", payload)
        if isinstance(data, dict) and isinstance(data.get("languages"), list):
            source = "stats"
            for item in data["languages"]:
                if isinstance(item, dict):
                    rows.append((str(item.get("name") or "?"),
                                 _seconds(item.get("total_seconds"))))
            total = _seconds(data.get("total_seconds")) or sum(v for _k, v in rows)
        elif isinstance(payload.get("languages"), list):
            source = "stats"
            for item in payload["languages"]:
                if isinstance(item, dict):
                    rows.append((str(item.get("name") or "?"),
                                 _seconds(item.get("total_seconds"))))
            total = _seconds(payload.get("total_seconds")) or sum(v for _k, v in rows)
        elif isinstance(data, list):
            # summaries: list of {range: {...}, languages: [...], ...}
            source = "summaries"
            agg: Dict[str, float] = {}
            for day in data:
                if not isinstance(day, dict):
                    continue
                for item in day.get("languages") or []:
                    if isinstance(item, dict):
                        name = str(item.get("name") or "?")
                        agg[name] = agg.get(name, 0.0) + _seconds(item.get("total_seconds"))
                total += _seconds((day.get("grand_total") or {}).get("total_seconds"))
            rows = list(agg.items())

    rows.sort(key=lambda kv: -kv[1])
    top = rows[:limit]
    total = total or sum(v for _k, v in rows)
    return {"ok": bool(rows), "source": source, "grand_total_seconds": total,
            "grand_total_human": _fmt(total), "entries": len(rows),
            "rows": [{"name": name, "seconds": round(seconds, 1),
                      "human": _fmt(seconds),
                      "percent": round(100.0 * seconds / total, 1) if total else 0.0}
                     for name, seconds in top]}


def _bar(percent: float, width: int = 12) -> str:
    filled = int(round(max(0.0, min(100.0, percent)) / 100.0 * width))
    return "█" * filled + "░" * (width - filled)


def render_markdown(summary: Dict[str, Any], title: str = "WakaTime stats") -> str:
    """Summary -> README-ready Markdown table (koi network, koi secret nahi)."""
    if not summary or not summary.get("ok"):
        return "_No WakaTime data: payload khali ya pehchana nahi gaya._"
    lines = ["### %s" % title, "",
             "_Total tracked: **%s**_ (source: `%s`)"
             % (summary.get("grand_total_human"), summary.get("source")),
             "",
             "| Language | Time | Share |", "|---|---|---|"]
    for row in summary.get("rows") or []:
        lines.append("| %s | %s | `%s` %.1f%% |"
                     % (row["name"], row["human"], _bar(row["percent"]),
                        row["percent"]))
    return "\n".join(lines)


def names_only(summary: Dict[str, Any]) -> List[str]:
    return [row["name"] for row in (summary.get("rows") or [])]
