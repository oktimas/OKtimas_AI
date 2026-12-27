"""Offline memory consolidation helpers.

Pure, stdlib-only functions: no network, no disk writes, no global state, and
input records are never mutated. Every returned record is a shallow copy.

Policy (documented and returned in ``consolidate(...)["policy"]``):

* Grouping key is the ISO week label ``YYYY-Www`` when ``weekly=True``;
  otherwise records are grouped by calendar day ``YYYY-MM-DD``.
* ``score = confidence * (1 + 0.5 * max(0, 1 - age_days / 30))``.  This is a
  modest recency boost: a brand-new record gains at most 50%, records 30 days
  old or older gain nothing.
* Within each group, the top ``keep_per_week`` records by score are kept; the
  rest are reported as dropped.
* Kept records from older groups have their confidence decayed by
  ``0.9 ** weeks_behind_newest_group`` (the newest group is undiminished).
  ``original_confidence`` retains the pre-decay value.
* Missing/invalid confidence is treated as 0.0; missing/invalid ``created_at``
  falls back to the reference ``now``.
"""

from __future__ import annotations

from datetime import datetime, timezone
from html import escape
from typing import Any, Mapping, Sequence

DECAY_FACTOR = 0.9
RECENCY_WINDOW_DAYS = 30.0
RECENCY_BOOST_MAX = 0.5
STALE_DAYS = 30
ELIGIBLE_SCORE = 0.7

_FIELDS = ("text", "confidence", "created_at")


def _coerce_now(now: Any = None) -> datetime:
    """Return a timezone-aware UTC reference time."""
    if now is None:
        return datetime.now(timezone.utc)
    if isinstance(now, str):
        return _parse_datetime(now, datetime.now(timezone.utc))
    if isinstance(now, datetime):
        return now if now.tzinfo else now.replace(tzinfo=timezone.utc)
    raise TypeError("now must be None, a datetime, or an ISO string")


def _parse_datetime(value: Any, fallback: datetime) -> datetime:
    """Parse an ISO timestamp, tolerating a trailing ``Z`` and naive values."""
    if isinstance(value, datetime):
        return value if value.tzinfo else value.replace(tzinfo=timezone.utc)
    if isinstance(value, str) and value.strip():
        try:
            parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
        except ValueError:
            return fallback
        return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)
    return fallback


def _confidence(record: Mapping[str, Any]) -> float:
    try:
        value = float(record.get("confidence", 0.0))
    except (TypeError, ValueError):
        return 0.0
    if value != value or value in (float("inf"), float("-inf")):  # NaN / inf
        return 0.0
    return min(1.0, max(0.0, value))


def _group_key(dt: datetime, weekly: bool) -> str:
    if weekly:
        iso = dt.isocalendar()
        return f"{iso.year}-W{iso.week:02d}"
    return dt.date().isoformat()


def _group_position(key: str, weekly: bool) -> int:
    """Monotonic integer used to measure distance from the newest group."""
    if weekly:
        year, week = key.split("-W", 1)
        return int(year) * 53 + int(week)
    year, month, day = key.split("-", 2)
    return int(year) * 10000 + int(month) * 100 + int(day)


def _boost(dt: datetime, now: datetime) -> float:
    age_days = max(0.0, (now - dt).total_seconds() / 86400.0)
    proximity = max(0.0, 1.0 - age_days / RECENCY_WINDOW_DAYS)
    return 1.0 + RECENCY_BOOST_MAX * proximity


def consolidate(
    records: Sequence[Mapping[str, Any]],
    now: Any = None,
    weekly: bool = True,
    keep_per_week: int = 5,
) -> dict:
    """Score, group, prune, and decay records without mutating them."""
    reference = _coerce_now(now)
    limit = max(1, int(keep_per_week))
    groups: dict[str, list[dict]] = {}
    dropped: list[dict] = []

    for index, record in enumerate(records or []):
        if not isinstance(record, Mapping):
            dropped.append({"index": index, "reason": "invalid_record", "week": None})
            continue
        created = _parse_datetime(record.get("created_at"), reference)
        key = _group_key(created, weekly)
        confidence = _confidence(record)
        groups.setdefault(key, []).append(
            {
                "index": index,
                "record": dict(record),
                "created": created,
                "week": key,
                "confidence": confidence,
                "score": confidence * _boost(created, reference),
            }
        )

    if not groups:
        return {
            "ok": True,
            "weeks": [],
            "kept": [],
            "dropped": dropped,
            "policy": {
                "grouping": "iso_week" if weekly else "calendar_day",
                "keep_per_group": limit,
                "decay_factor": DECAY_FACTOR,
                "recency_window_days": RECENCY_WINDOW_DAYS,
                "recency_boost_max": RECENCY_BOOST_MAX,
                "score_formula": "confidence * (1 + 0.5 * max(0, 1 - age_days/30))",
                "decay_formula": "confidence * 0.9 ** weeks_behind_newest_group",
                "input_count": len(records or []),
                "mutated_input": False,
            },
        }

    newest = max(_group_position(key, weekly) for key in groups)
    kept: list[dict] = []
    week_rows: list[dict] = []

    for key in sorted(groups, key=lambda item: _group_position(item, weekly)):
        items = sorted(groups[key], key=lambda item: (-item["score"], item["index"]))
        retained = items[:limit]
        rejected = items[limit:]
        distance = newest - _group_position(key, weekly)
        factor = DECAY_FACTOR ** distance

        for item in retained:
            copy = dict(item["record"])
            decayed = item["confidence"] * factor
            copy.update(
                {
                    "text": copy.get("text", ""),
                    "confidence": round(decayed, 6),
                    "original_confidence": item["confidence"],
                    "created_at": item["created"].isoformat(),
                    "week": key,
                    "score": round(item["score"], 6),
                    "final_score": round(decayed * _boost(item["created"], reference), 6),
                    "decay_factor": round(factor, 6),
                }
            )
            kept.append(copy)

        for item in rejected:
            dropped.append(
                {
                    "index": item["index"],
                    "text": item["record"].get("text", ""),
                    "week": key,
                    "score": round(item["score"], 6),
                    "reason": "week_limit",
                }
            )

        week_rows.append(
            {
                "week": key,
                "total": len(items),
                "kept": len(retained),
                "dropped": len(rejected),
                "decay_factor": round(factor, 6),
                "avg_score": round(sum(item["score"] for item in items) / len(items), 6),
            }
        )

    return {
        "ok": True,
        "weeks": week_rows,
        "kept": kept,
        "dropped": dropped,
        "policy": {
            "grouping": "iso_week" if weekly else "calendar_day",
            "keep_per_group": limit,
            "group_count": len(groups),
            "decay_factor": DECAY_FACTOR,
            "recency_window_days": RECENCY_WINDOW_DAYS,
            "recency_boost_max": RECENCY_BOOST_MAX,
            "score_formula": "confidence * (1 + 0.5 * max(0, 1 - age_days/30))",
            "decay_formula": "confidence * 0.9 ** weeks_behind_newest_group",
            "input_count": len(records or []),
            "mutated_input": False,
        },
    }


def health_report(records: Sequence[Mapping[str, Any]], now: Any = None) -> dict:
    """Return aggregate memory health metrics in ``[0, 1]`` where applicable."""
    reference = _coerce_now(now)
    items = [item for item in (records or []) if isinstance(item, Mapping)]
    total = len(items)

    stale_count = 0
    empty_count = 0
    confidences: list[float] = []
    texts: list[str] = []

    for item in items:
        text = item.get("text")
        if not isinstance(text, str) or not text.strip():
            empty_count += 1
        else:
            texts.append(text)
        created = _parse_datetime(item.get("created_at"), reference)
        if (reference - created).days > STALE_DAYS:
            stale_count += 1
        confidences.append(_confidence(item))

    seen: set[str] = set()
    duplicate_count = 0
    for text in texts:
        if text in seen:
            duplicate_count += 1
        else:
            seen.add(text)

    avg_confidence = round(sum(confidences) / total, 6) if total else 0.0
    structure = 1.0 - min(1.0, (stale_count + duplicate_count + empty_count) / total) if total else 0.0
    score = round(max(0.0, min(1.0, 0.7 * structure + 0.3 * avg_confidence)), 6)
    eligible = total > 0 and score >= ELIGIBLE_SCORE

    return {
        "ok": True,
        "total": total,
        "avg_confidence": avg_confidence,
        "stale_count": stale_count,
        "duplicate_count": duplicate_count,
        "empty_count": empty_count,
        "score": score,
        "eligible": eligible,
        "policy": {
            "stale_after_days": STALE_DAYS,
            "eligible_score": ELIGIBLE_SCORE,
            "score_formula": "0.7 * (1 - problems/total) + 0.3 * avg_confidence",
        },
    }


def render_report(report: Mapping[str, Any]) -> str:
    """Render a report as escaped HTML (all keys and values are escaped)."""
    rows = []
    for key, value in sorted(report.items(), key=lambda item: str(item[0])):
        if isinstance(value, (list, tuple)):
            rendered = ", ".join(str(part) for part in value)
        elif isinstance(value, Mapping):
            rendered = "; ".join(f"{k}={v}" for k, v in sorted(value.items(), key=lambda i: str(i[0])))
        else:
            rendered = str(value)
        rows.append(
            "<tr><th>{}</th><td>{}</td></tr>".format(
                escape(str(key)), escape(rendered)
            )
        )
    return (
        "<!doctype html><html><head><meta charset='utf-8'>"
        "<title>Memory Consolidation Report</title></head><body>"
        "<h1>Memory Consolidation Report</h1><table>"
        + "".join(rows)
        + "</table></body></html>"
    )


__all__ = [
    "consolidate",
    "health_report",
    "render_report",
    "DECAY_FACTOR",
    "RECENCY_WINDOW_DAYS",
    "RECENCY_BOOST_MAX",
]
