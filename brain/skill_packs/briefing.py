"""Executive briefing generator (BLUF one-pager) from structured findings."""
from datetime import datetime
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _lines(value):
    if isinstance(value, str):
        return [item.strip() for item in value.splitlines() if item.strip()]
    if isinstance(value, (list, tuple)):
        return [str(item).strip() for item in value if str(item).strip()]
    return []


def _section(title, items, marker="-"):
    body = "\n".join(f"{marker} {item}" for item in items)
    return f"{title}\n{body}" if items else ""


def render_brief(topic="", bottom_line="", findings=None, implications=None,
                 actions=None, decisions=None, risks=None, sources=None,
                 audience="Leadership", date=None):
    """Return the executive one-pager as plain text."""
    topic = str(topic or "").strip() or "Executive Briefing"
    stamp = date or datetime.now().strftime("%Y-%m-%d")
    parts = [
        "=" * 62,
        f"EXECUTIVE BRIEFING: {topic}",
        f"Date: {stamp} | Prepared for: {audience}",
        "=" * 62,
    ]
    bottom = " ".join(_lines(bottom_line)) or "Not provided."
    parts += ["", "BOTTOM LINE", "-" * 62, bottom]
    for title, items in (
        ("KEY FINDINGS", findings),
        ("IMPLICATIONS", implications),
        ("RECOMMENDED ACTIONS", actions),
        ("DECISIONS REQUIRED", decisions),
        ("RISKS", risks),
        ("SOURCES", sources),
    ):
        block = _section(title, _lines(items))
        if block:
            parts += ["", block]
    return "\n".join(parts).strip() + "\n"


def executive_brief(topic="", bottom_line="", findings=None, implications=None,
                    actions=None, decisions=None, risks=None, sources=None,
                    audience="Leadership", date=None, docx_path=""):
    """Render the brief and optionally save it as a DOCX deliverable."""
    text = render_brief(
        topic, bottom_line, findings, implications, actions, decisions,
        risks, sources, audience, date,
    )
    result = {"topic": topic, "text": text, "docx_path": ""}
    if docx_path:
        from brain.skill_packs.docx_tools import create
        blocks = [{"type": "heading", "text": "BOTTOM LINE", "level": 1},
                  {"type": "paragraph", "text": " ".join(_lines(bottom_line))}]
        for title, items in (
            ("KEY FINDINGS", findings), ("IMPLICATIONS", implications),
            ("RECOMMENDED ACTIONS", actions), ("DECISIONS REQUIRED", decisions),
            ("RISKS", risks), ("SOURCES", sources),
        ):
            lines = _lines(items)
            if lines:
                blocks.append({"type": "heading", "text": title, "level": 1})
                blocks.extend({"type": "bullet", "text": item} for item in lines)
        created = create(
            out=docx_path,
            title=f"Executive Briefing: {topic}",
            blocks=blocks,
            footer=f"{audience} | {date or datetime.now().strftime('%Y-%m-%d')}",
        )
        result["docx_path"] = created["out"]
    return result
