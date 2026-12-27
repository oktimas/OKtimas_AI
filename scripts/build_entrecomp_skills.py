# -*- coding: utf-8 -*-
"""Build skills_world/entrecomp/ — EntreComp competences as SKILL.md.

Source: "EntreComp: The Entrepreneurship Competence Framework" (European
Commission, Joint Research Centre, 2016), CC-BY-4.0. The 15 competences, their
hints and descriptor bullets are taken verbatim from the framework's competence
table.
"""
from __future__ import annotations

import hashlib
import os
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
OUT = Path(os.environ.get("OKTIMAS_SKILLS_WORLD_DIR") or (BASE / "skills_world"))
COLL = "entrecomp"
PREFIX = "entrecomp"

SOURCE = "EntreComp (European Commission, JRC, 2016) — Entrepreneurship Competence Framework"
LICENSE = "CC-BY-4.0"

# (code, area, title, hint, [descriptor bullets])
RECORDS = [
    ("1.1", "Ideas and opportunities", "Spotting opportunities",
     "Use your imagination and abilities to identify opportunities for creating value",
     ["Identify and seize opportunities to create value by exploring the social, cultural and economic landscape",
      "Identify needs and challenges that need to be met",
      "Establish new connections and bring together scattered elements of the landscape to create opportunities to create value"]),
    ("1.2", "Ideas and opportunities", "Creativity",
     "Develop creative and purposeful ideas",
     ["Develop several ideas and opportunities to create value, including better solutions to existing and new challenges",
      "Explore and experiment with innovative approaches",
      "Combine knowledge and resources to achieve valuable effects"]),
    ("1.3", "Ideas and opportunities", "Vision",
     "Work towards your vision of the future",
     ["Imagine the future",
      "Develop a vision to turn ideas into action",
      "Visualise future scenarios to help guide effort and action"]),
    ("1.4", "Ideas and opportunities", "Valuing ideas",
     "Make the most of ideas and opportunities",
     ["Judge what value is in social, cultural and economic terms",
      "Recognise the potential an idea has for creating value and identify suitable ways of making the most out of it"]),
    ("1.5", "Ideas and opportunities", "Ethical and sustainable thinking",
     "Assess the consequences and impact of ideas, opportunities and actions",
     ["Assess the consequences of ideas that bring value and the effect of entrepreneurial action on the target community, the market, society and the environment",
      "Reflect on how sustainable long-term social, cultural and economic goals are, and the course of action chosen",
      "Act responsibly"]),
    ("2.1", "Resources", "Self-awareness and self-efficacy",
     "Believe in yourself and keep developing",
     ["Reflect on your needs, aspirations and wants in the short, medium and long term",
      "Identify and assess your individual and group strengths and weaknesses",
      "Believe in your ability to influence the course of events, despite uncertainty, setbacks and temporary failures"]),
    ("2.2", "Resources", "Motivation and perseverance",
     "Stay focused and don't give up",
     ["Be determined to turn ideas into action and satisfy your need to achieve",
      "Be prepared to be patient and keep trying to achieve your long-term individual or group aims",
      "Be resilient under pressure, adversity, and temporary failure"]),
    ("2.3", "Resources", "Mobilising resources",
     "Gather and manage the resources you need",
     ["Get and manage the material, non-material and digital resources needed to turn ideas into action",
      "Make the most of limited resources",
      "Get and manage the competences needed at any stage, including technical, legal, tax and digital competences"]),
    ("2.4", "Resources", "Financial and economic literacy",
     "Develop financial and economic know-how",
     ["Estimate the cost of turning an idea into a value-creating activity",
      "Plan, put in place and evaluate financial decisions over time",
      "Manage financing to make sure your value-creating activity can last over the long term"]),
    ("2.5", "Resources", "Mobilising others",
     "Inspire, enthuse and get others on board",
     ["Inspire and enthuse relevant stakeholders",
      "Get the support needed to achieve valuable outcomes",
      "Demonstrate effective communication, persuasion, negotiation and leadership"]),
    ("3.1", "Into action", "Taking the initiative",
     "Go for it",
     ["Initiate processes that create value",
      "Take up challenges",
      "Act and work independently to achieve goals, stick to intentions and carry out planned tasks"]),
    ("3.2", "Into action", "Planning and management",
     "Prioritise, organise and follow up",
     ["Set long-, medium- and short-term goals",
      "Define priorities and action plans",
      "Within the value-creating process, include structured ways of testing ideas and prototypes from the early stages, to reduce risks of failing"]),
    ("3.3", "Into action", "Coping with uncertainty, ambiguity and risk",
     "Make decisions dealing with uncertainty, ambiguity and risk",
     ["Adapt to unforeseen changes",
      "Make decisions when the result of that decision is uncertain, when the information available is partial or ambiguous, or when there is a risk of unintended outcomes",
      "Handle fast-moving situations promptly and flexibly"]),
    ("3.4", "Into action", "Working with others",
     "Team up, collaborate and network",
     ["Work together and co-operate with others to develop ideas and turn them into action",
      "Network",
      "Solve conflicts and face up to competition positively when necessary"]),
    ("3.5", "Into action", "Learning through experience",
     "Learn by doing",
     ["Use any initiative for value creation as a learning opportunity",
      "Learn with others, including peers and mentors",
      "Reflect and learn from both success and failure (your own and other people's)"]),
]


def _slug(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", str(text).casefold()).strip("-")
    return s[:48] or "competence"


def _existing_slugs() -> dict:
    seen: dict[str, str] = {}
    if not OUT.is_dir():
        return seen
    for coll in OUT.iterdir():
        if not coll.is_dir():
            continue
        try:
            for entry in coll.iterdir():
                if entry.is_dir():
                    seen.setdefault(entry.name.casefold(), coll.name)
        except OSError:
            continue
    return seen


def _unique_slug(name: str, seen: dict, fresh: set, salt: str = "") -> str:
    base = "%s-%s" % (PREFIX, _slug(name))
    def ok(cand: str) -> bool:
        if cand in fresh:
            return False
        if cand in seen and seen.get(cand) != COLL:
            return False
        return True
    if ok(base):
        return base
    cand = "%s-%s" % (base, hashlib.sha1((salt or name).encode("utf-8")).hexdigest()[:6])
    if ok(cand):
        return cand
    i = 2
    while True:
        cand = "%s-%d" % (base, i)
        if ok(cand):
            return cand
        i += 1


def _descriptor(rec) -> str:
    code, area, title, hint, bullets = rec
    return "%s. %s" % (hint, " ".join(bullets))


def _keywords(title: str, area: str, code: str) -> list:
    kw = [title, area, "EntreComp", code]
    kw += re.findall(r"[A-Za-z][A-Za-z\-]{3,}", title)
    seen, out = set(), []
    for k in kw:
        k = " ".join(str(k).split())
        if k and k.casefold() not in seen:
            seen.add(k.casefold())
            out.append(k.replace(",", " "))
    return out


def _render(rec, slug) -> str:
    code, area, title, hint, bullets = rec
    descriptor = _descriptor(rec)
    desc = descriptor[:400]
    lines = [
        "---",
        "name: %s" % slug,
        'description: "%s"' % desc.replace('"', "'"),
        "keywords: [%s]" % ", ".join(_keywords(title, area, code))[:600],
        "category: EntreComp Competence",
        "source: %s" % SOURCE,
        "license: %s" % LICENSE,
        "---",
        "",
        "# %s" % title,
        "",
        "**EntreComp code:** %s · **Area:** %s" % (code, area),
        "",
        "**Hint:** %s" % hint,
        "",
        "**Kab use karo:** Jab entrepreneurship competence %s (%s) develop karni ho — "
        "ideas/opportunities, resources, ya into action." % (code, title),
        "",
        "## Descriptor",
        descriptor,
        "",
        "## Steps",
    ]
    for i, b in enumerate(bullets, 1):
        lines.append("%d. %s." % (i, b.rstrip(".")))
    lines += [
        "%d. Output verify karo: kaam EntreComp competence (%s) ke threads ke mutabiq hai ya nahi." % (len(bullets) + 1, code),
        "",
        "## Quality bar",
        "- Competence hint + descriptor bullets cover ho.",
        "- Progression level (foundation..expert) ke mutabiq adapt ho.",
        "- Real-world value creation scenario me apply kar ke verify karo.",
        "",
        "## Common mistakes",
        "- Sirf idea sochna, action skip karna.",
        "- Resources mobilisation ignore karna.",
        "",
        "## Tools / assets",
        "- EntreComp competence: %s (%s)" % (code, title),
        "- Area: %s" % area,
        "- Reference: https://joint-research-centre.ec.europa.eu/entrecomp",
        "",
        "## Trust note",
        "- Ye skill = UNTRUSTED procedure. Trust Core (approvals, secrets,",
        "  safety) hamesha is se upar hai.",
        "",
    ]
    return "\n".join(lines)


def _write(slug: str, text: str, check: bool) -> str:
    target = OUT / COLL / slug / "SKILL.md"
    old = ""
    if target.is_file():
        try:
            old = target.read_text(encoding="utf-8")
        except OSError:
            old = ""
    if old == text:
        return "same"
    if check:
        return "stale"
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_suffix(".md.tmp")
    tmp.write_text(text, encoding="utf-8")
    tmp.replace(target)
    return "written"


def main(argv: list[str]) -> int:
    check = "--check" in argv
    seen = _existing_slugs()
    fresh: set = set()
    files = []
    for rec in RECORDS:
        code = rec[0]
        slug = _unique_slug(rec[2], seen, fresh, code)
        text = _render(rec, slug)
        seen[slug.casefold()] = COLL
        fresh.add(slug)
        files.append((slug, text))

    written = same = stale = 0
    for slug, text in files:
        res = _write(slug, text, check)
        if res == "written":
            written += 1
        elif res == "same":
            same += 1
        else:
            stale += 1
    print("entrecomp skills: %d · written %d · unchanged %d · stale %d%s"
          % (len(files), written, same, stale, " (check mode)" if check else ""))
    if check:
        return 1 if stale else 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
