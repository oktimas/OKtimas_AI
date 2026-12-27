# -*- coding: utf-8 -*-
"""Build skills_world/digcomp-2-2/ — DigComp 2.2 competences as SKILL.md.

Source: "DigComp 2.2: The Digital Competence Framework for Citizens" (European
Commission, Joint Research Centre, 2022), CC-BY-4.0. The 21 competences and
their descriptors are taken verbatim from the framework's accessible version
(Annex 4); this builder embeds them so the tree is reproducible offline.

Collections: digcomp-2-2 (21 skills, one per competence).
"""
from __future__ import annotations

import hashlib
import os
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
OUT = Path(os.environ.get("OKTIMAS_SKILLS_WORLD_DIR") or (BASE / "skills_world"))
COLL = "digcomp-2-2"
PREFIX = "digcomp"

SOURCE = "DigComp 2.2 (European Commission, JRC, 2022) — Digital Competence Framework for Citizens"
LICENSE = "CC-BY-4.0"

# (code, area, title, descriptor)
RECORDS = [
    ("1.1", "Information and data literacy",
     "Browsing, searching and filtering data, information and digital content",
     "To articulate information needs, to search for data, information and content in digital environments, to access them and to navigate between them. To create and update personal search strategies."),
    ("1.2", "Information and data literacy",
     "Evaluating data, information and digital content",
     "To analyse, compare and critically evaluate the credibility and reliability of sources of data, information and digital content. To analyse, interpret and critically evaluate the data, information and digital content."),
    ("1.3", "Information and data literacy",
     "Managing data, information and digital content",
     "To organise, store and retrieve data, information and content in digital environments. To organise and process them in a structured environment."),
    ("2.1", "Communication and collaboration",
     "Interacting through digital technologies",
     "To interact through a variety of digital technologies and to understand appropriate digital communication means for a given context."),
    ("2.2", "Communication and collaboration",
     "Sharing through digital technologies",
     "To share data, information and digital content with others through appropriate digital technologies. To act as an intermediary, to know about referencing and attribution practices."),
    ("2.3", "Communication and collaboration",
     "Engaging in citizenship through digital technologies",
     "To participate in society through the use of public and private digital services. To seek opportunities for self-empowerment and for participatory citizenship through appropriate digital technologies."),
    ("2.4", "Communication and collaboration",
     "Collaborating through digital technologies",
     "To use digital tools and technologies for collaborative processes, and for co-construction and co-creation of data, resources and knowledge."),
    ("2.5", "Communication and collaboration",
     "Netiquette",
     "To be aware of behavioural norms and know-how while using digital technologies and interacting in digital environments. To adapt communication strategies to the specific audience and to be aware of cultural and generational diversity in digital environments."),
    ("2.6", "Communication and collaboration",
     "Managing digital identity",
     "To create and manage one or multiple digital identities, to be able to protect one's own reputation, to deal with the data that one produces through several digital tools, environments and services."),
    ("3.1", "Digital content creation",
     "Developing digital content",
     "To create and edit digital content in different formats, to express oneself through digital means."),
    ("3.2", "Digital content creation",
     "Integrating and re-elaborating digital content",
     "To modify, refine, improve and integrate information and content into an existing body of knowledge to create new, original and relevant content and knowledge."),
    ("3.3", "Digital content creation",
     "Copyright and licenses",
     "To understand how copyright and licenses apply to data, digital information and content."),
    ("3.4", "Digital content creation",
     "Programming",
     "To plan and develop a sequence of understandable instructions for a computing system to solve a given problem or perform a specific task."),
    ("4.1", "Safety",
     "Protecting devices",
     "To protect devices and digital content, and to understand risks and threats in digital environments. To know about safety and security measures and to have due regard to reliability and privacy."),
    ("4.2", "Safety",
     "Protecting personal data and privacy",
     "To protect personal data and privacy in digital environments. To understand how to use and share personally identifiable information while being able to protect oneself and others from damages. To understand that digital services use a \"Privacy policy\" to inform how personal data is used."),
    ("4.3", "Safety",
     "Protecting health and well-being",
     "To be able to avoid health-risks and threats to physical and psychological well-being while using digital technologies. To be able to protect oneself and others from possible dangers in digital environments (e.g. cyber bullying). To be aware of digital technologies for social well-being and social inclusion."),
    ("4.4", "Safety",
     "Protecting the environment",
     "To be aware of the environmental impact of digital technologies and their use."),
    ("5.1", "Problem solving",
     "Solving technical problems",
     "To identify technical problems when operating devices and using digital environments, and to solve them (from troubleshooting to solving more complex problems)."),
    ("5.2", "Problem solving",
     "Identifying needs and technological responses",
     "To assess needs and to identify, evaluate, select and use digital tools and possible technological responses to solve them. To adjust and customise digital environments to personal needs (e.g. accessibility)."),
    ("5.3", "Problem solving",
     "Creatively using digital technology",
     "To use digital tools and technologies to create knowledge and to innovate processes and products. To engage individually and collectively in cognitive processing to understand and resolve conceptual problems and problem situations in digital environments."),
    ("5.4", "Problem solving",
     "Identifying digital competence gaps",
     "To understand where one's own digital competence needs to be improved or updated. To be able to support others with their digital competence development. To seek opportunities for self-development and to keep up-to-date with the digital evolution."),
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
    kw = [title, area, "DigComp", code]
    kw += re.findall(r"[A-Za-z][A-Za-z\-]{3,}", title)
    seen, out = set(), []
    for k in kw:
        k = " ".join(str(k).split())
        if k and k.casefold() not in seen:
            seen.add(k.casefold())
            out.append(k.replace(",", " "))
    return out


def _render(rec, slug) -> str:
    code, area, title, descriptor = rec
    desc = descriptor[:400]
    steps = _steps(descriptor)
    lines = [
        "---",
        "name: %s" % slug,
        'description: "%s"' % desc.replace('"', "'"),
        "keywords: [%s]" % ", ".join(_keywords(title, area, code))[:600],
        "category: DigComp 2.2 Competence",
        "source: %s" % SOURCE,
        "license: %s" % LICENSE,
        "---",
        "",
        "# %s" % title,
        "",
        "**DigComp 2.2 code:** %s · **Area:** %s" % (code, area),
        "",
        "**Kab use karo:** Jab digital competence %s (%s) se related kaam karna ho — "
        "information/data literacy, communication, content creation, safety, ya problem solving." % (code, title),
        "",
        "## Descriptor",
        descriptor,
        "",
        "## Steps",
    ]
    for i, s in enumerate(steps, 1):
        lines.append("%d. %s" % (i, s))
    lines += [
        "%d. Output verify karo: result DigComp 2.2 descriptor (%s) ke mutabiq hai ya nahi." % (len(steps) + 1, code),
        "",
        "## Quality bar",
        "- Descriptor ke keywords (knowledge, skills, attitudes) cover ho.",
        "- Proficiency level (Foundation..Highly specialised) ke mutabiq adapt ho.",
        "- Real-world scenario me apply kar ke verify karo.",
        "",
        "## Common mistakes",
        "- Sirf tool use sikhana, underlying competence skip karna.",
        "- Privacy/safety (Area 4) ignore karna.",
        "",
        "## Tools / assets",
        "- DigComp 2.2 competence: %s (%s)" % (code, title),
        "- Area: %s" % area,
        "- Reference: https://joint-research-centre.ec.europa.eu/digcomp",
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
    print("digcomp-2-2 skills: %d · written %d · unchanged %d · stale %d%s"
          % (len(files), written, same, stale, " (check mode)" if check else ""))
    if check:
        return 1 if stale else 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
