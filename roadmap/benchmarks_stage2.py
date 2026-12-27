"""Stage-2 benchmarking utilities: trend storage, comparisons, CI checks, reports.

Stdlib only, fully offline. File helpers create parent directories and keep a
bounded JSONL history. Rendering helpers escape their input; the PDF writer
emits a minimal, valid single-page PDF with a correct xref table.
"""

from __future__ import annotations

import json
import os
import tempfile
from html import escape
from typing import Any, Mapping, Sequence

DEFAULT_MAX_ROWS = 500
DEFAULT_TREND_LIMIT = 50
_META_KEYS = {"ts", "suite", "score", "overall", "ok", "eligible", "verdict", "max_rows"}


def _require_entry(entry: Any) -> dict:
    if not isinstance(entry, Mapping):
        raise ValueError("entry must be a mapping")
    for field in ("ts", "suite", "score"):
        if field not in entry:
            raise ValueError(f"entry missing required field: {field}")
    try:
        float(entry["score"])
    except (TypeError, ValueError):
        raise ValueError("entry['score'] must be numeric") from None
    return dict(entry)


def _read_lines(path: str) -> list[dict]:
    try:
        with open(path, "r", encoding="utf-8") as handle:
            raw_lines = handle.readlines()
    except FileNotFoundError:
        return []
    rows: list[dict] = []
    for line in raw_lines:
        line = line.strip()
        if not line:
            continue
        try:
            parsed = json.loads(line)
        except (ValueError, TypeError):
            continue
        if isinstance(parsed, dict):
            rows.append(parsed)
    return rows


def _atomic_write(path: str, payload: str) -> None:
    directory = os.path.dirname(os.path.abspath(path))
    if directory:
        os.makedirs(directory, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(prefix=".trend-", suffix=".tmp", dir=directory)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(payload)
        os.replace(tmp_path, path)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise


def append_trend(path: str, entry: Mapping[str, Any], max_rows: int = DEFAULT_MAX_ROWS) -> dict:
    """Append one validated entry to a bounded JSONL trend file.

    Returns ``{"ok", "count", "path"}`` on success and ``{"ok": False,
    "error", "count", "path"}`` without touching the file on validation error.
    """
    norm_path = os.fspath(path)
    try:
        clean = _require_entry(entry)
        limit = max(1, int(max_rows))
    except (ValueError, TypeError) as exc:
        return {"ok": False, "error": str(exc), "count": len(_read_lines(norm_path)), "path": norm_path}

    rows = _read_lines(norm_path)
    rows.append(clean)
    rows = rows[-limit:]
    payload = "".join(
        json.dumps(row, sort_keys=True, ensure_ascii=False) + "\n" for row in rows
    )
    _atomic_write(norm_path, payload)
    return {"ok": True, "count": len(rows), "path": norm_path}


def read_trend(path: str, limit: int = DEFAULT_TREND_LIMIT) -> list[dict]:
    """Return the last ``limit`` valid rows in chronological order."""
    rows = _read_lines(os.fspath(path))
    if limit is None:
        return rows
    count = max(0, int(limit))
    return rows[-count:] if count else []


def _scores(report: Any) -> dict[str, float]:
    if not isinstance(report, Mapping):
        return {}
    source = report.get("categories")
    if not isinstance(source, Mapping):
        source = report
    scores: dict[str, float] = {}
    for key, value in source.items():
        if key in _META_KEYS and source is report:
            continue
        try:
            number = float(value)
        except (TypeError, ValueError):
            continue
        if number == number and number not in (float("inf"), float("-inf")):
            scores[str(key)] = number
    return scores


def _overall(report: Any, scores: dict[str, float]) -> float | None:
    if not isinstance(report, Mapping):
        return None
    raw = report.get("score", report.get("overall"))
    try:
        return float(raw)
    except (TypeError, ValueError):
        return sum(scores.values()) / len(scores) if scores else None


def compare(baseline: Mapping[str, Any], current: Mapping[str, Any], regression_threshold: float = 0.05) -> dict:
    """Compare per-category scores; a drop >= threshold is a regression.

    Verdict is ``regression`` if any category regresses, ``improved`` if the
    overall score rises by more than the threshold, else ``stable``.
    """
    threshold = max(0.0, float(regression_threshold))
    base_scores = _scores(baseline)
    curr_scores = _scores(current)
    base_overall = _overall(baseline, base_scores)
    curr_overall = _overall(current, curr_scores)

    deltas = {
        key: round(curr_scores.get(key, 0.0) - base_scores.get(key, 0.0), 6)
        for key in sorted(set(base_scores) | set(curr_scores))
    }
    regressions = sorted(key for key, delta in deltas.items() if delta <= -threshold)
    overall_delta = (
        round(curr_overall - base_overall, 6)
        if base_overall is not None and curr_overall is not None
        else None
    )

    if regressions:
        verdict = "regression"
    elif overall_delta is not None and overall_delta > threshold:
        verdict = "improved"
    else:
        verdict = "stable"

    return {
        "ok": True,
        "deltas": deltas,
        "regressions": regressions,
        "overall_delta": overall_delta,
        "verdict": verdict,
        "eligible": bool(base_scores and curr_scores),
        "threshold": threshold,
    }


def ci_check(runs: Sequence[Mapping[str, Any]], threshold: float = 0.05) -> dict:
    """Check the latest run against the previous one and the earlier best.

    ``best`` is the highest overall score among runs before the latest one, so
    a genuine new high is never flagged as a regression against itself.
    """
    history = list(runs or [])
    if len(history) < 2:
        return {
            "ok": False,
            "alerts": ["insufficient_runs"],
            "verdict": "stable",
            "eligible": False,
            "run_count": len(history),
        }

    previous, latest = history[-2], history[-1]
    previous_result = compare(previous, latest, threshold)
    earlier = history[:-1]
    best_index = max(
        range(len(earlier)),
        key=lambda index: (_overall(earlier[index], _scores(earlier[index])) or float("-inf"), index),
    )
    best_result = compare(earlier[best_index], latest, threshold)

    alerts: list[dict] = []
    if previous_result["verdict"] == "regression":
        alerts.append(
            {
                "kind": "regression_vs_previous",
                "categories": previous_result["regressions"],
                "overall_delta": previous_result["overall_delta"],
            }
        )
    if best_result["verdict"] == "regression":
        alerts.append(
            {
                "kind": "regression_vs_best",
                "categories": best_result["regressions"],
                "overall_delta": best_result["overall_delta"],
            }
        )

    verdict = "regression" if alerts else (
        "improved" if previous_result["verdict"] == "improved" else "stable"
    )
    return {
        "ok": True,
        "alerts": alerts,
        "verdict": verdict,
        "eligible": previous_result["eligible"] and best_result["eligible"],
        "run_count": len(history),
        "vs_previous": previous_result,
        "vs_best": best_result,
    }


def _flatten(report: Any, prefix: str = "") -> list[str]:
    lines: list[str] = []
    if isinstance(report, Mapping):
        for key, value in sorted(report.items(), key=lambda item: str(item[0])):
            label = f"{prefix}.{key}" if prefix else str(key)
            if isinstance(value, Mapping):
                lines.extend(_flatten(value, label))
            elif isinstance(value, (list, tuple)):
                lines.append(f"{label}: {', '.join(str(part) for part in value)}")
            else:
                lines.append(f"{label}: {value}")
    else:
        lines.append(str(report))
    return lines


def render_html(report: Mapping[str, Any]) -> str:
    """Render a report as escaped HTML (keys and values both escaped)."""
    rows = []
    for line in _flatten(report):
        if ":" in line:
            key, value = line.split(":", 1)
            rows.append(
                "<tr><th>{}</th><td>{}</td></tr>".format(escape(key), escape(value.strip()))
            )
        else:
            rows.append(f"<tr><td colspan='2'>{escape(line)}</td></tr>")
    return (
        "<!doctype html><html><head><meta charset='utf-8'>"
        "<title>Benchmark Report</title></head><body>"
        "<h1>Benchmark Report</h1><table>" + "".join(rows) + "</table></body></html>"
    )


def _pdf_escape(text: str) -> str:
    return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def render_pdf(report: Mapping[str, Any]) -> bytes:
    """Build a minimal valid one-page PDF containing flattened report text."""
    lines = _flatten(report)
    if not lines:
        lines = ["(empty report)"]
    stream_lines = []
    for line in lines[:60]:
        safe = _pdf_escape(line[:95])
        stream_lines.append(safe)
    content = (
        "BT\n/F1 10 Tf\n40 760 Td\n14 TL\n"
        + "\n".join(f"({line}) Tj T*" for line in stream_lines)
        + "\nET\n"
    )
    content_bytes = content.encode("latin-1", "replace")

    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
        b"/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        b"<< /Length " + str(len(content_bytes)).encode("ascii") + b" >>\nstream\n"
        + content_bytes + b"endstream",
    ]

    out = bytearray(b"%PDF-1.4\n")
    offsets: list[int] = []
    for number, body in enumerate(objects, start=1):
        offsets.append(len(out))
        out += f"{number} 0 obj\n".encode("ascii") + body + b"\nendobj\n"

    xref_offset = len(out)
    out += f"xref\n0 {len(objects) + 1}\n".encode("ascii")
    out += b"0000000000 65535 f \n"
    for offset in offsets:
        out += f"{offset:010d} 00000 n \n".encode("ascii")
    out += (
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_offset}\n%%EOF\n"
    ).encode("ascii")
    return bytes(out)


__all__ = [
    "append_trend",
    "read_trend",
    "compare",
    "ci_check",
    "render_html",
    "render_pdf",
    "DEFAULT_MAX_ROWS",
]
