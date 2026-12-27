r"""Read-only audit viewer with redaction and honest chain status.

No mutation, no network. If the audit file has no hash fields, the viewer says
so plainly instead of pretending a chain was verified.
"""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

DEFAULT_AUDIT = Path(r"C:\Users\Ibm\OneDrive\Desktop\OKtimas_AI\brain\safety_audit.jsonl")
_SECRET = re.compile(r"(sk-[A-Za-z0-9_\-]{8,}|ghp_[A-Za-z0-9]{8,}|AKIA[A-Z0-9]{8,})")


def _redact(text: str) -> str:
    return _SECRET.sub(lambda m: m.group(0)[:4] + "***MASKED***", text)


def read_entries(path=None, limit: int = 200) -> list[dict]:
    path = Path(path) if path else DEFAULT_AUDIT
    if not path.is_file():
        return []
    rows = []
    with path.open("r", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                item = json.loads(line)
            except ValueError:
                item = {"ts": None, "act": "unparseable", "raw": line[:200]}
            if isinstance(item, dict):
                item = {k: _redact(v) if isinstance(v, str) else v for k, v in item.items()}
                rows.append(item)
    return rows[-max(1, int(limit)):]


def verify_chain(entries: list[dict]) -> dict:
    """Verify the chain, reporting any older plain prefix honestly."""
    try:
        from roadmap.audit_chain import verify as _verify
    except Exception:
        _verify = None
    if _verify is not None:
        return _verify(entries)
    chained = [e for e in entries if "prev_hash" in e and "hash" in e]
    if not chained:
        return {"ok": True, "mode": "plain", "verified": None,
                "note": "no hash fields in visible window; chain not claimed"}
    return {"ok": False, "mode": "unknown", "verified": len(chained),
            "note": "audit_chain module unavailable; chain not claimed"}


def summary(entries: list[dict]) -> dict:
    counts = Counter(str(e.get("act", "unknown")) for e in entries)
    return {
        "ok": True,
        "entries": len(entries),
        "acts": counts.most_common(12),
        "first_ts": str(entries[0].get("ts")) if entries else None,
        "last_ts": str(entries[-1].get("ts")) if entries else None,
    }


def build(path=None, limit: int = 200) -> dict:
    entries = read_entries(path, limit)
    out = summary(entries)
    out["chain"] = verify_chain(entries)
    out["entries"] = entries
    return out


def render_html(report: dict) -> str:
    from html import escape
    rows = report.get("entries", [])
    count = len(rows) if isinstance(rows, list) else int(rows or 0)
    lines = ["<h2>Audit log viewer</h2>", "<p>entries={} first={} last={}</p>".format(
        escape(str(count)), escape(str(report.get("first_ts"))),
        escape(str(report.get("last_ts"))))]
    chain = report.get("chain", {})
    lines.append("<p>chain_mode={} verified={} ok={}</p>".format(
        escape(str(chain.get("mode"))), escape(str(chain.get("verified"))),
        escape(str(chain.get("ok")))))
    lines.append("<table border='1'><tr><th>ts</th><th>act</th><th>detail</th></tr>")
    rows = report.get("entries", [])
    if isinstance(rows, list):
        for row in rows[-100:]:
            detail = str(row.get("d", row.get("raw", "")))[:300]
            lines.append("<tr><td>{}</td><td>{}</td><td>{}</td></tr>".format(
                escape(str(row.get("ts"))), escape(str(row.get("act"))), escape(detail)))
    lines.append("</table>")
    return "\n".join(lines)
