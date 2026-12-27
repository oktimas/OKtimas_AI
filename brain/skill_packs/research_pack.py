"""Research orchestration pack ported from the research-agent demo.

Upgrade over the original: deterministic planning, explicit output contracts,
and a zero-LLM quality audit that can be run before any report is shipped.
"""
import re

_ROLE_ORDER = ("lead", "researcher", "data_analyst", "report_writer")

ROLES = {
    "lead": {
        "title": "Lead Research Coordinator",
        "mission": (
            "Decompose the request into 2-4 independent subtopics, dispatch one "
            "researcher per subtopic in parallel, then run analysis and writing."
        ),
        "rules": [
            "Never research or write the report yourself; delegate every phase.",
            "Each researcher gets one precise question and 3+ independent sources.",
            "Do not start analysis until every researcher has reported.",
            "Return a short status with deliverable paths, not a lecture.",
        ],
        "tools": ["subagents", "task"],
    },
    "researcher": {
        "title": "Principal Investigator",
        "mission": (
            "Answer one subtopic with dated, independent, primary-source evidence."
        ),
        "rules": [
            "Record source title, URL, publication date, and the exact supporting sentence.",
            "Prefer filings, papers, official statistics, and vendor documentation.",
            "Reject undated marketing claims in fast-moving domains.",
            "Flag contradictions explicitly instead of picking a side silently.",
        ],
        "tools": ["web_search", "fetch", "write"],
    },
    "data_analyst": {
        "title": "Quantitative Analyst",
        "mission": (
            "Turn research notes into a verified evidence table and clear charts."
        ),
        "rules": [
            "Every number needs metric, value, unit, period, and source.",
            "Recompute growth rates and deltas instead of restating them.",
            "Charts must have labeled axes, units, and a source line.",
            "Report gaps and unreliable series instead of interpolating silently.",
        ],
        "tools": ["read", "write", "python"],
    },
    "report_writer": {
        "title": "Executive Report Writer",
        "mission": (
            "Synthesize notes, data, and charts into a decision-ready report."
        ),
        "rules": [
            "Lead with the bottom line, then evidence, implications, and actions.",
            "Cite every factual sentence inline and list dated sources at the end.",
            "Label estimates and inferences; never present them as facts.",
            "Run the report audit before declaring completion.",
        ],
        "tools": ["read", "write", "brief", "documents"],
    },
}

DEFAULT_ANGLES = (
    ("Landscape", "current state, key definitions, and state of the art"),
    ("Evidence", "quantitative data, benchmarks, and measured trends"),
    ("Players", "major vendors, funders, market structure, and money flows"),
    ("Risks", "constraints, failure modes, regulation, and outlook"),
)

WORKFLOW = (
    "decompose",
    "dispatch_researchers",
    "collect_notes",
    "quantify_and_chart",
    "write_report",
    "audit_report",
)

DELIVERABLES = (
    "evidence table (metric, value, unit, period, source)",
    "cited report (markdown + DOCX/PDF)",
    "executive briefing with bottom line",
    "audit result with unresolved issues",
)

_MIN_REPORT_CHARS = 400
_PLACEHOLDERS = ("todo", "tbd", "lorem ipsum", "[citation needed]", "insert here")


def plan(topic="", subtopics=None, max_researchers=4):
    """Return a deterministic orchestration plan for a research request."""
    topic = str(topic or "").strip()
    if not topic:
        raise ValueError("topic is required")
    if subtopics is not None:
        if not isinstance(subtopics, (list, tuple)) or not subtopics:
            raise ValueError("subtopics must be a non-empty list")
        angles = [
            {"name": f"Angle {index + 1}", "question": str(item).strip()[:300]}
            for index, item in enumerate(subtopics)
        ]
    else:
        angles = [
            {"name": name, "question": f"{topic}: {focus}"}
            for name, focus in DEFAULT_ANGLES
        ]
    limit = max(1, min(int(max_researchers), len(angles)))
    if any(not angle["question"] for angle in angles):
        raise ValueError("subtopic questions must not be empty")
    return {
        "topic": topic,
        "angles": angles[:limit],
        "workflow": list(WORKFLOW),
        "deliverables": list(DELIVERABLES),
        "roles": list(_ROLE_ORDER),
    }


def directive(role):
    """Return an execution directive for one research role."""
    data = ROLES.get(str(role or "").strip().casefold())
    if not data:
        raise ValueError(f"unknown role; choose from: {', '.join(_ROLE_ORDER)}")
    lines = [
        f"ROLE — {data['title']}",
        f"Mission: {data['mission']}",
        "Rules:",
    ]
    lines.extend(f"- {rule}" for rule in data["rules"])
    lines.append(f"Tools: {', '.join(data['tools'])}")
    return "\n".join(lines)


def team_definition():
    """Return the agent definitions used to wire this pack into a swarm."""
    return {
        role: {
            "title": data["title"],
            "description": data["mission"],
            "directive": directive(role),
            "tools": list(data["tools"]),
        }
        for role, data in ROLES.items()
    }


def audit_report(text, sources=None):
    """Deterministic quality gate for a research deliverable."""
    raw = str(text or "")
    body = raw.strip()
    urls = sorted(set(re.findall(r"https?://[^\s)\]\"'>]+", raw)))
    source_count = len(sources) if isinstance(sources, (list, tuple)) else 0
    issues = []

    if len(body) < _MIN_REPORT_CHARS:
        issues.append(f"report is shorter than {_MIN_REPORT_CHARS} characters")
    if source_count < 2 and len(urls) < 2:
        issues.append("fewer than two independent sources")
    if not re.search(r"bottom\s*line", body, re.IGNORECASE):
        issues.append("missing bottom-line section")
    if not re.search(r"^#{1,6}\s+\S", body, re.MULTILINE):
        issues.append("no structured headings")
    lowered = body.casefold()
    found = [marker for marker in _PLACEHOLDERS if marker in lowered]
    if found:
        issues.append(f"placeholders present: {', '.join(found)}")
    if re.search(r"\b(best|fastest|largest|world[- ]class)\b", lowered) and not urls:
        issues.append("superlative used without a dated source")

    return {
        "ok": not issues,
        "chars": len(body),
        "urls": urls,
        "source_count": source_count or len(urls),
        "issues": issues,
    }
