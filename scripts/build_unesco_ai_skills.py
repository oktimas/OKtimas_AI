# -*- coding: utf-8 -*-
"""Build skills_world/unesco-ai-students/ — UNESCO AI Competency Framework
for Students (AI CFS) competencies as SKILL.md.

Source: "AI competency framework for students" (UNESCO, 2024), CC-BY-SA-3.0
IGO (UNESCO publications). The 12 competency blocks (4 aspects x 3
progression levels) and their descriptors are taken from Chapter 3/4 of
the framework. Descriptors marked "(paraphrased)" are condensed from the
framework's curricular goals/assessment text rather than verbatim.

Collections: unesco-ai-students (12 skills, one per competency block).
"""
from __future__ import annotations

import hashlib
import os
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
OUT = Path(os.environ.get("OKTIMAS_SKILLS_WORLD_DIR") or (BASE / "skills_world"))
COLL = "unesco-ai-students"
PREFIX = "unesco-ai"

SOURCE = "UNESCO AI Competency Framework for Students (UNESCO, 2024)"
LICENSE = "CC-BY-SA-3.0-IGO"

# (code, area/aspect, level, title, descriptor)
RECORDS = [
    ("1.1", "Human-centred mindset", "Understand", "Human agency",
     "Students are expected to be able to recognize that AI is human-led and that the decisions of AI creators influence how AI systems impact human rights, human-AI interaction, and their own lives and societies."),
    ("1.2", "Human-centred mindset", "Apply", "Human accountability",
     "Students are expected to be able to understand and exercise human accountability in the conceptualization, design and use of AI systems. (paraphrased from framework assessment text)"),
    ("1.3", "Human-centred mindset", "Create", "Citizenship in the era of AI",
     "Students are expected to be able to build critical views on the impact of AI on human societies and expand their human-centred values to promoting the design and use of AI for inclusive and sustainable development."),
    ("2.1", "Ethics of AI", "Understand", "Embodied ethics",
     "Students are expected to develop a basic understanding of the issues underlying key ethical debates around AI, including the impact of AI on human rights, social justice, inclusion, equity and climate change within their local context and personal lives."),
    ("2.2", "Ethics of AI", "Apply", "Safe and responsible use",
     "Students are expected to be able to carry out responsible AI practices in compliance with ethical principles and locally applicable regulations."),
    ("2.3", "Ethics of AI", "Create", "Ethics by design",
     "Students are expected to be able to adopt an ethics-by-design approach to the design, assessment and use of AI tools as well as the review and adaptation of AI."),
    ("3.1", "AI techniques and applications", "Understand", "AI foundations",
     "Students are expected to develop basic knowledge, understanding and skills on AI."),
    ("3.2", "AI techniques and applications", "Apply", "Application skills",
     "Students are expected to be able to construct an age-appropriate knowledge structure on data, AI algorithms and programming, and acquire transferable application skills. Students are expected to be able to critically evaluate and leverage free and/or open-source AI tools, programming libraries and datasets."),
    ("3.3", "AI techniques and applications", "Create", "Creating AI tools",
     "Students are expected to be able to develop task-based AI tools and customize AI toolkits and coding to solve authentic problems. (paraphrased from framework curricular goals)"),
    ("4.1", "AI system design", "Understand", "Problem scoping",
     "Students are expected to be able to understand the importance of 'AI problem scoping' as the starting point for AI innovation."),
    ("4.2", "AI system design", "Apply", "Architecture design",
     "Students are expected to be able to assess, select and configure AI architecture frameworks and components for prototype AI systems. (paraphrased from framework assessment text)"),
    ("4.3", "AI system design", "Create", "Iteration and feedback loops",
     "Students are expected to be able to iterate and refine AI systems through testing and feedback loops. (paraphrased from framework text)"),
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


def _steps(descriptor: str) -> list:
    parts = [p.strip() for p in re.split(r"(?<=[.!?])\s+", descriptor.strip()) if p.strip()]
    return [p.rstrip(".") + "." for p in parts]


def _keywords(title: str, area: str, code: str) -> list:
    kw = [title, area, "UNESCO", "AI", code]
    kw += re.findall(r"[A-Za-z][A-Za-z\-]{3,}", title)
    seen, out = set(), []
    for k in kw:
        k = " ".join(str(k).split())
        if k and k.casefold() not in seen:
            seen.add(k.casefold())
            out.append(k.replace(",", " "))
    return out


def _render(rec, slug) -> str:
    code, area, level, title, descriptor = rec
    desc = descriptor[:400]
    steps = _steps(descriptor)
    lines = [
        "---",
        "name: %s" % slug,
        'description: "%s"' % desc.replace('"', "'"),
        "keywords: [%s]" % ", ".join(_keywords(title, area, code))[:600],
        "category: UNESCO AI Competency (Student)",
        "source: %s" % SOURCE,
        "license: %s" % LICENSE,
        "---",
        "",
        "# %s" % title,
        "",
        "**UNESCO AI CFS code:** %s · **Aspect:** %s · **Level:** %s" % (code, area, level),
        "",
        "**Kab use karo:** Jab student AI competency %s (%s) develop karni ho — "
        "human-centred mindset, ethics of AI, AI techniques, ya AI system design." % (code, title),
        "",
        "## Descriptor",
        descriptor,
        "",
        "## Steps",
    ]
    for i, s in enumerate(steps, 1):
        lines.append("%d. %s" % (i, s))
    lines += [
        "%d. Output verify karo: kaam UNESCO AI CFS competency (%s) ke mutabiq hai ya nahi." % (len(steps) + 1, code),
        "",
        "## Quality bar",
        "- Descriptor ke main aspects (knowledge, skills, values) cover ho.",
        "- 4 aspects x 3 levels (Understand/Apply/Create) ka interrelation consider ho.",
        "- Real-world AI education scenario me apply kar ke verify karo.",
        "",
        "## Common mistakes",
        "- AI ko sirf technical skill samajh kar human-centred mindset skip karna.",
        "- Ethics by design ko baad me add karna (design phase me hi embed karo).",
        "",
        "## Tools / assets",
        "- UNESCO AI CFS competency: %s (%s)" % (code, title),
        "- Aspect: %s · Level: %s" % (area, level),
        "- Reference: https://www.unesco.org/en/articles/ai-competency-framework-students",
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
    print("unesco-ai-students skills: %d · written %d · unchanged %d · stale %d%s"
          % (len(files), written, same, stale, " (check mode)" if check else ""))
    if check:
        return 1 if stale else 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
