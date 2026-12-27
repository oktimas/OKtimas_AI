# -*- coding: utf-8 -*-
"""Build skills_world/unesco-ict-cft/ — UNESCO ICT Competency Framework
for Teachers (ICT CFT) Version 3 competencies as SKILL.md.

Source: "UNESCO ICT Competency Framework for Teachers" (UNESCO, 2018),
CC-BY-SA-3.0-IGO (https://unesdoc.unesco.org/ark:/48223/pf0000265721).
The 18 competencies (6 aspects x 3 levels: Knowledge Acquisition /
Knowledge Deepening / Knowledge Creation) and their objective codes are
taken from Chapter IV tables of the framework. Objective codes (KA.x.y,
KD.x.y, KC.x.y) are verbatim from the framework; the competency statements
are the "Teachers can ..." statements from the same tables.

Collections: unesco-ict-cft (18 skills, one per competency).
"""
from __future__ import annotations

import hashlib
import os
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
OUT = Path(os.environ.get("OKTIMAS_SKILLS_WORLD_DIR") or (BASE / "skills_world"))
COLL = "unesco-ict-cft"
PREFIX = "unesco-ict"

SOURCE = "UNESCO ICT Competency Framework for Teachers (UNESCO, 2018)"
LICENSE = "CC-BY-SA-3.0-IGO"

ASPECTS = {
    1: "Understanding ICT in Education Policy",
    2: "Curriculum and Assessment",
    3: "Pedagogy",
    4: "Application of Digital Skills",
    5: "Organization and Administration",
    6: "Teacher Professional Learning",
}

LEVELS = {
    "KA": "Knowledge Acquisition",
    "KD": "Knowledge Deepening",
    "KC": "Knowledge Creation",
}

# (code, aspect_no, level_code, title, competency_statement, objectives)
RECORDS = [
    ("KA.1", 1, "KA", "Policy Understanding",
     "Articulate how their classroom practices correspond to and support institutional and/or national policy.",
     ["KA.1.a", "KA.1.b"]),
    ("KA.2", 2, "KA", "Basic Knowledge",
     "Analyse curriculum standards and identify how ICT can be used pedagogically to support attainment of the standards.",
     ["KA.2.a", "KA.2.b", "KA.2.c"]),
    ("KA.3", 3, "KA", "ICT-enhanced Teaching",
     "Make appropriate ICT choices to support specific teaching and learning methodologies.",
     ["KA.3.a", "KA.3.b", "KA.3.c"]),
    ("KA.4", 4, "KA", "Application",
     "Identify the function of hardware components and common productivity software applications, and be able to use them.",
     ["KA.4.a", "KA.4.b", "KA.4.c", "KA.4.d", "KA.4.e", "KA.4.f", "KA.4.g",
      "KA.4.h", "KA.4.i", "KA.4.j", "KA.4.k", "KA.4.l", "KA.4.m", "KA.4.n"]),
    ("KA.5", 5, "KA", "Standard Classroom",
     "Organize the physical environment to ensure technology supports different learning methodologies in an inclusive manner.",
     ["KA.5.a", "KA.5.b", "KA.5.c", "KA.5.d"]),
    ("KA.6", 6, "KA", "Digital Literacy",
     "Use ICT to support their professional development.",
     ["KA.6.a", "KA.6.b", "KA.6.c", "KA.6.d", "KA.6.e"]),
    ("KD.1", 1, "KD", "Policy Application",
     "Design, modify and implement classroom practices that support institutional and/or national policies, international commitments, and social priorities.",
     ["KD.1.a"]),
    ("KD.2", 2, "KD", "Knowledge Application",
     "Integrate ICT across subject content, teaching and assessment processes, and grade levels, and create a conducive ICT-enhanced learning environment where students, supported by ICT, demonstrate mastery of curriculum standards.",
     ["KD.2.a", "KD.2.b", "KD.2.c", "KD.2.d"]),
    ("KD.3", 3, "KD", "Complex Problem-solving",
     "Design ICT-supported project-based learning activities and use ICT to facilitate students to create, implement and monitor project plans, and solve complex problems.",
     ["KD.3.a", "KD.3.b", "KD.3.c", "KD.3.d", "KD.3.e", "KD.3.f"]),
    ("KD.4", 4, "KD", "Infusion",
     "Blend varied digital tools and resources to create an integrated digital learning environment to support students' higher-order thinking and problem-solving skills.",
     ["KD.4.a", "KD.4.b", "KD.4.c", "KD.4.d", "KD.4.e", "KD.4.f", "KD.4.g"]),
    ("KD.5", 5, "KD", "Collaborative Groups",
     "Use digital tools flexibly to facilitate collaborative learning, manage students and other learning partners, and administer the learning process.",
     ["KD.5.a", "KD.5.b", "KD.5.c", "KD.5.d", "KD.5.e"]),
    ("KD.6", 6, "KD", "Networking",
     "Use technology to interact with professional networks to support their own professional development.",
     ["KD.6.a", "KD.6.b", "KD.6.c"]),
    ("KC.1", 1, "KC", "Policy Innovation",
     "Critique institutional and national education policies alike, suggest revisions, design improvements and speculate on the impact of these changes.",
     ["KC.1.a", "KC.1.b", "KC.1.c"]),
    ("KC.2", 2, "KC", "Knowledge Society Skills",
     "Determine how best to incorporate student-centred and collaborative learning to ensure mastery of multidisciplinary curriculum standards.",
     ["KC.2.a", "KC.2.b", "KC.2.c", "KC.2.d", "KC.2.e"]),
    ("KC.3", 3, "KC", "Self-management",
     "While determining learning parameters, encourage student self-management in student-centred and collaborative learning.",
     ["KC.3.a", "KC.3.b", "KC.3.c", "KC.3.d", "KC.3.e"]),
    ("KC.4", 4, "KC", "Transformation",
     "Design knowledge communities and use digital tools to support pervasive learning.",
     ["KC.4.a", "KC.4.b", "KC.4.c", "KC.4.d"]),
    ("KC.5", 5, "KC", "Learning Organizations",
     "Play a leadership role in devising a technology strategy for their school to turn it into a learning organization.",
     ["KC.5.a", "KC.5.b", "KC.5.c", "KC.5.d"]),
    ("KC.6", 6, "KC", "Teacher as Innovator",
     "Continually develop, experiment, coach, innovate, and share best practice to determine how the school can best be served by technology.",
     ["KC.6.a", "KC.6.b", "KC.6.c", "KC.6.d", "KC.6.e"]),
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


def _steps(descriptor: str, objectives: list) -> list:
    out = ["%s (see framework for full description)." % o for o in objectives]
    parts = [p.strip() for p in re.split(r"(?<=[.!?])\s+", descriptor.strip()) if p.strip()]
    return [p.rstrip(".") + "." for p in parts] + out


def _keywords(title: str, aspect: str, code: str, level: str) -> list:
    kw = [title, aspect, "UNESCO", "ICT", "CFT", code, level, "teacher"]
    kw += re.findall(r"[A-Za-z][A-Za-z\-]{3,}", title)
    seen, out = set(), []
    for k in kw:
        k = " ".join(str(k).split())
        if k and k.casefold() not in seen:
            seen.add(k.casefold())
            out.append(k.replace(",", " "))
    return out


def _render(rec, slug) -> str:
    code, aspect_no, level_code, title, descriptor, objectives = rec
    aspect = ASPECTS[aspect_no]
    level = LEVELS[level_code]
    desc = descriptor[:400]
    steps = _steps(descriptor, objectives)
    lines = [
        "---",
        "name: %s" % slug,
        'description: "%s"' % desc.replace('"', "'"),
        "keywords: [%s]" % ", ".join(_keywords(title, aspect, code, level))[:600],
        "category: UNESCO ICT Competency (Teacher)",
        "source: %s" % SOURCE,
        "license: %s" % LICENSE,
        "---",
        "",
        "# %s" % title,
        "",
        "**UNESCO ICT CFT code:** %s · **Aspect:** %s · **Level:** %s" % (code, aspect, level),
        "",
        "**Kab use karo:** Jab teacher ICT competency %s (%s) develop karni ho — "
        "UNESCO ICT CFT ke 6 aspects (policy, curriculum, pedagogy, digital skills, "
        "organization, professional learning) ke 3 levels (Knowledge Acquisition / "
        "Deepening / Creation) me se." % (code, title),
        "",
        "## Descriptor",
        descriptor,
        "",
        "## Objectives",
    ]
    for o in objectives:
        lines.append("- %s" % o)
    lines += [
        "",
        "## Steps",
    ]
    for i, s in enumerate(steps, 1):
        lines.append("%d. %s" % (i, s))
    lines += [
        "%d. Output verify karo: kaam UNESCO ICT CFT competency (%s) ke mutabiq hai ya nahi." % (len(steps) + 1, code),
        "",
        "## Quality bar",
        "- Descriptor ke main aspects (knowledge, skills, values) cover ho.",
        "- 6 aspects x 3 levels ka interrelation consider ho.",
        "- Real-world teacher ICT scenario me apply kar ke verify karo.",
        "",
        "## Common mistakes",
        "- ICT ko sirf technical skill samajh kar policy/pedagogy skip karna.",
        "- Accessibility / inclusive design ko baad me add karna (design phase me hi embed karo).",
        "",
        "## Tools / assets",
        "- UNESCO ICT CFT competency: %s (%s)" % (code, title),
        "- Aspect: %s · Level: %s" % (aspect, level),
        "- Objectives: %s" % ", ".join(objectives),
        "- Reference: https://www.unesco.org/en/digital-competencies-skills/ict-cft",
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
        slug = _unique_slug(rec[3], seen, fresh, code)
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
    print("unesco-ict-cft skills: %d · written %d · unchanged %d · stale %d%s"
          % (len(files), written, same, stale, " (check mode)" if check else ""))
    if check:
        return 1 if stale else 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
