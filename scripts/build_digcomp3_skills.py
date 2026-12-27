# -*- coding: utf-8 -*-
"""Build skills_world/digcomp-3-0/ — DigComp 3.0 competences as SKILL.md.

Source: "DigComp 3.0: European Digital Competence Framework" (European
Commission, Joint Research Centre, 2025), CC-BY-4.0. The 21 competences and
their descriptors are taken verbatim from Table 2 of the report (JRC144121).

Collections: digcomp-3-0 (21 skills, one per competence).
"""
from __future__ import annotations

import hashlib
import os
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
OUT = Path(os.environ.get("OKTIMAS_SKILLS_WORLD_DIR") or (BASE / "skills_world"))
COLL = "digcomp-3-0"
PREFIX = "digcomp3"

SOURCE = "DigComp 3.0 (European Commission, JRC, 2025) — European Digital Competence Framework"
LICENSE = "CC-BY-4.0"

# (code, area, title, descriptor)
RECORDS = [
    ("1.1", "Information search, evaluation and management",
     "Browsing, searching and filtering information",
     "To articulate information needs, to know how and where to search for information and content in digital environments, and to access and navigate between them. To select appropriate digital tools to create, implement and update searches in digital environments and to be able to distinguish between relevant and irrelevant information and content."),
    ("1.2", "Information search, evaluation and management",
     "Evaluating information",
     "To assess and compare the credibility and reliability of sources of information and content in digital environments. To interpret and critically evaluate information and content in digital environments, and the processes used to generate them."),
    ("1.3", "Information search, evaluation and management",
     "Managing information",
     "To organise, store and retrieve information and data in digital environments. To collect, process and analyse information and data in structured digital environments."),
    ("2.1", "Communication and collaboration",
     "Interacting through and with digital technologies",
     "To interact through and with a variety of digital technologies, and to use appropriate digital communication for a given context."),
    ("2.2", "Communication and collaboration",
     "Sharing through digital technologies",
     "To share information and content ethically and responsibly with others through appropriate digital technologies."),
    ("2.3", "Communication and collaboration",
     "Engaging in citizenship through digital technologies",
     "To participate in society through the ethical and responsible use of digital platforms and services. To seek opportunities for self-empowerment and participation through appropriate digital technologies. To be aware of and assert one's rights, and to exercise choice, in digital environments."),
    ("2.4", "Communication and collaboration",
     "Collaborating through digital technologies",
     "To use digital technologies ethically and responsibly for collaborative purposes, and for the co-construction and co-creation of information, resources and knowledge."),
    ("2.5", "Communication and collaboration",
     "Digital behaviour",
     "To be aware of behavioural norms, and to know how to behave respectfully while using digital technologies and interacting in digital environments. To adapt communication to specific contexts, and to be aware of and respect cultural, generational and other diversity in digital environments."),
    ("2.6", "Communication and collaboration",
     "Managing digital identity",
     "To manage one or multiple digital identities. To take actions to help protect one's digital reputation (how one is perceived based on online presence), and to manage one's digital footprint (the data that is produced through use of and by digital platforms and services)."),
    ("3.1", "Content creation",
     "Developing digital content",
     "To use digital technologies ethically and responsibly to create and edit a variety of content. To express oneself through digital means."),
    ("3.2", "Content creation",
     "Integrating and re-elaborating digital content",
     "To modify, refine and integrate new information and content into existing knowledge and resources to create new and original content and knowledge."),
    ("3.3", "Content creation",
     "Copyright and licences",
     "To understand how copyright and licences, as well as associated legal and ethical issues, apply to digital content, and how to correctly apply them."),
    ("3.4", "Content creation",
     "Computational thinking and programming",
     "To understand and implement steps to analyse a problem, recognise sub-problems, and plan and develop a sequence of instructions for a computing system to solve a given problem or to perform a specific task."),
    ("4.1", "Safety, wellbeing and responsible use",
     "Protecting devices",
     "To apply safety and cybersecurity measures in order to protect digital devices and content. To be aware of the evolving nature of risks and threats in digital environments, and to have due regard to security of digital devices and their contents."),
    ("4.2", "Safety, wellbeing and responsible use",
     "Protecting personal data and privacy",
     "To be aware of and exercise one's rights in relation to personal data and privacy in digital environments. To evaluate and manage privacy risks and protect personal data and privacy in digital environments. To use and share one's own and others' personal data safely, ethically and responsibly."),
    ("4.3", "Safety, wellbeing and responsible use",
     "Supporting wellbeing",
     "To use digital technologies in ways that support wellbeing and inclusion. To minimise risks and threats to physical, mental and social wellbeing of oneself and others while using digital technologies. To balance usage of digital technologies with offline activities to support wellbeing. To take action to help protect oneself and others from possible dangers in digital environments (e.g. cyberbullying, harmful content), and to know how to respond to such dangers."),
    ("4.4", "Safety, wellbeing and responsible use",
     "Environmental impacts of digital technologies",
     "To be aware of the environmental impacts of digital technologies, including device production, operation, repair, recycling, disposal, data storage infrastructure, energy consumption and usage of tools and applications. To take action to reduce such impact and to use digital technologies to support sustainability."),
    ("5.1", "Problem identification and solving",
     "Identifying and solving technical problems",
     "To identify technical problems when operating digital devices and in digital environments, and to solve them through a variety of means."),
    ("5.2", "Problem identification and solving",
     "Identifying needs and digital technological responses",
     "To assess one's own and others' needs and to evaluate, select, use and adapt digital technologies to meet these needs. To adjust and customise digital environments to the contexts, goals and needs (e.g. accessibility) of oneself and others."),
    ("5.3", "Problem identification and solving",
     "Creatively using digital technologies",
     "To use digital technologies to make improvements in or new solutions for processes and products, using a human-centric approach. To engage individually and collectively in critical thinking processes, and the creative and purposeful use of digital technologies, to understand and resolve conceptual problems and problem situations."),
    ("5.4", "Problem identification and solving",
     "Identifying and addressing digital competence needs",
     "To recognise where one's own digital competence needs to be improved or updated. To address digital competence needs within a broader process of lifelong learning, building capacity and autonomy. To support others with their digital competence development. To stay informed about digital technological developments and their personal, professional and societal implications."),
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
    kw = [title, area, "DigComp", "DigComp 3.0", code]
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
        "category: DigComp 3.0 Competence",
        "source: %s" % SOURCE,
        "license: %s" % LICENSE,
        "---",
        "",
        "# %s" % title,
        "",
        "**DigComp 3.0 code:** %s · **Area:** %s" % (code, area),
        "",
        "**Kab use karo:** Jab digital competence %s (%s) se related kaam karna ho — "
        "information, communication, content creation, safety, ya problem solving." % (code, title),
        "",
        "## Descriptor",
        descriptor,
        "",
        "## Steps",
    ]
    for i, s in enumerate(steps, 1):
        lines.append("%d. %s" % (i, s))
    lines += [
        "%d. Output verify karo: result DigComp 3.0 descriptor (%s) ke mutabiq hai ya nahi." % (len(steps) + 1, code),
        "",
        "## Quality bar",
        "- Descriptor ke keywords (knowledge, skills, attitudes) cover ho.",
        "- Proficiency level (Basic..Highly advanced) ke mutabiq adapt ho.",
        "- Real-world scenario me apply kar ke verify karo.",
        "",
        "## Common mistakes",
        "- Sirf tool use sikhana, underlying competence skip karna.",
        "- Safety/wellbeing (Area 4) ignore karna.",
        "",
        "## Tools / assets",
        "- DigComp 3.0 competence: %s (%s)" % (code, title),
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
    print("digcomp-3-0 skills: %d · written %d · unchanged %d · stale %d%s"
          % (len(files), written, same, stale, " (check mode)" if check else ""))
    if check:
        return 1 if stale else 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
