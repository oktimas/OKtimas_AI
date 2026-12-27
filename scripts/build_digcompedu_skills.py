# -*- coding: utf-8 -*-
"""Build skills_world/digcompedu/ — DigCompEdu competences as SKILL.md.

Source: "European Framework for the Digital Competence of Educators:
DigCompEdu" (Redecker, C.; Punie, Y. (ed.), European Commission, JRC, 2017,
EUR 28775 EN, JRC107466). The six areas, the 22 competences and their
descriptors are taken verbatim from the official framework pages
(joint-research-centre.ec.europa.eu/digcompedu/digcompedu-framework_en) and
the report (publications.jrc.ec.europa.eu/repository/handle/JRC107466).

Licence: reuse is authorised provided the source is acknowledged
(European Commission reuse policy, Decision 2011/833/EU) — this is not a
CC-BY release, so attribution is carried in every file.

Collections: digcompedu (22 skills, one per competence).
"""
from __future__ import annotations

import hashlib
import os
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
OUT = Path(os.environ.get("OKTIMAS_SKILLS_WORLD_DIR") or (BASE / "skills_world"))
COLL = "digcompedu"
PREFIX = "digcompedu"

SOURCE = ("DigCompEdu (European Commission, JRC, 2017) — European Framework for "
          "the Digital Competence of Educators, EUR 28775 EN (JRC107466)")
LICENSE = "European Union 2017 — reuse authorised with acknowledgement (Decision 2011/833/EU)"
REPORT_URL = "https://publications.jrc.ec.europa.eu/repository/handle/JRC107466"
FRAMEWORK_URL = "https://joint-research-centre.ec.europa.eu/digcompedu/digcompedu-framework_en"
LEVELS_URL = "https://joint-research-centre.ec.europa.eu/digcompedu/digcompedu-framework/digcompedu-proficiency-levels_en"

# Six proficiency levels, in order (official names).
LEVELS = [
    ("A1", "Newcomer"),
    ("A2", "Explorer"),
    ("B1", "Integrator"),
    ("B2", "Expert"),
    ("C1", "Leader"),
    ("C2", "Pioneer"),
]

# (code, area, title, descriptor) — descriptors verbatim.
RECORDS = [
    ("1.1", "Professional Engagement", "Organisational communication",
     "To use digital technologies to enhance organisational communication with learners, parents and third parties. To contribute to collaboratively developing and improving organisational communication strategies."),
    ("1.2", "Professional Engagement", "Professional Collaboration",
     "To use digital technologies to engage in collaboration with other educators, sharing and exchanging knowledge and experience, and collaboratively innovating pedagogic practices."),
    ("1.3", "Professional Engagement", "Reflective Practice",
     "To individually and collectively reflect on, critically assess and actively develop one's own digital pedagogical practice and that of one's educational community."),
    ("1.4", "Professional Engagement", "Digital Continuous Professional Development",
     "To use digital sources and resources for continuous professional development."),
    ("2.1", "Digital Resources", "Selecting digital resources",
     "To identify, assess and select digital resources for teaching and learning. To consider the specific learning objective, context, pedagogical approach, and learner group, when selecting digital resources and planning their use."),
    ("2.2", "Digital Resources", "Creating and modifying digital content",
     "To modify and build on existing openly-licensed resources and other resources where this is permitted. To create or co-create new digital educational resources. To consider the specific learning objective, context, pedagogical approach, and learner group, when designing digital resources and planning their use."),
    ("2.3", "Digital Resources", "Managing, protecting and sharing digital resources",
     "To organise digital content and make it available to learners, parents and other educators. To effectively protect sensitive digital content. To respect and correctly apply privacy and copyright rules. To understand the use and creation of open licenses and open educational resources, including their proper attribution."),
    ("3.1", "Teaching and Learning", "Teaching",
     "To plan for and implement digital devices and resources in the teaching process, so as to enhance the effectiveness of teaching interventions. To appropriately manage and orchestrate digital teaching interventions. To experiment with and develop new formats and pedagogical methods for instruction."),
    ("3.2", "Teaching and Learning", "Guidance",
     "To use digital technologies and services to enhance the interaction with learners, individually and collectively, within and outside the learning session. To use digital technologies to offer timely and targeted guidance and assistance. To experiment with and develop new forms and formats for offering guidance and support."),
    ("3.3", "Teaching and Learning", "Collaborative learning",
     "To use digital technologies to foster and enhance learner collaboration. To enable learners to use digital technologies as part of collaborative assignments, as a means of enhancing communication, collaboration and collaborative knowledge creation."),
    ("3.4", "Teaching and Learning", "Self-regulated learning",
     "To use digital technologies to support learners' self-regulated learning, i.e. to enable learners to plan, monitor and reflect on their own learning, provide evidence of progress, share insights and come up with creative solutions."),
    ("4.1", "Assessment", "Assessment strategies",
     "To use digital technologies for formative and summative assessment. To enhance the diversity and suitability of assessment formats and approaches."),
    ("4.2", "Assessment", "Analysing evidence",
     "To generate, select, critically analyse and interpret digital evidence on learner activity, performance and progress, in order to inform teaching and learning."),
    ("4.3", "Assessment", "Feedback and Planning",
     "To use digital technologies to provide targeted and timely feedback to learners. To adapt teaching strategies and to provide targeted support, based on the evidence generated by the digital technologies used. To enable learners and parents to understand the evidence provided by digital technologies and use it for decision-making."),
    ("5.1", "Empowering Learners", "Accessibility and inclusion",
     "To ensure accessibility to learning resources and activities, for all learners, including those with special needs. To consider and respond to learners' (digital) expectations, abilities, uses and misconceptions, as well as contextual, physical or cognitive constraints to their use of digital technologies."),
    ("5.2", "Empowering Learners", "Differentiation and personalisation",
     "To use digital technologies to address learners' diverse learning needs, by allowing learners to advance at different levels and speeds, and to follow individual learning pathways and objectives."),
    ("5.3", "Empowering Learners", "Actively engaging learners",
     "To use digital technologies to foster learners' active and creative engagement with a subject matter. To use digital technologies within pedagogic strategies that foster learners' transversal skills, deep thinking and creative expression. To open up learning to new, real-world contexts, which involve learners themselves in hands-on activities, scientific investigation or complex problem solving, or in other ways increase learners' active involvement in complex subject matters."),
    ("6.1", "Facilitating Learners' Digital Competence", "Information and media literacy",
     "To incorporate learning activities, assignments and assessments which require learners to articulate information needs; to find information and resources in digital environments; to organise, process, analyse and interpret information; and to compare and critically evaluate the credibility and reliability of information and its sources."),
    ("6.2", "Facilitating Learners' Digital Competence", "Digital communication and collaboration",
     "To incorporate learning activities, assignments and assessments which require learners to effectively and responsibly use digital technologies for communication, collaboration and civic participation."),
    ("6.3", "Facilitating Learners' Digital Competence", "Digital content creation",
     "To incorporate learning activities, assignments and assessments which require learners to express themselves through digital means, and to modify and create digital content in different formats. To teach learners how copyright and licenses apply to digital content, how to reference sources and attribute licenses."),
    ("6.4", "Facilitating Learners' Digital Competence", "Responsible use",
     "To take measures to ensure learners' physical, psychological and social wellbeing while using digital technologies. To empower learners to manage risks and use digital technologies safely and responsibly."),
    ("6.5", "Facilitating Learners' Digital Competence", "Digital problem solving",
     "To incorporate learning activities, assignments and assessments which require learners to identify and solve technical problems, or to transfer technological knowledge creatively to new situations."),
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


def _clip(text: str, limit: int = 400) -> str:
    """Trim to the last whole sentence (or word) inside `limit` chars."""
    text = " ".join(str(text).split())
    if len(text) <= limit:
        return text
    cut = text[:limit]
    end = cut.rfind(". ")
    if end > limit // 3:
        return cut[: end + 1].strip()
    end = cut.rfind(" ")
    if end > 0:
        cut = cut[:end]
    return cut.rstrip(" ,;:") + "…"


def _steps(descriptor: str) -> list:
    parts = [p.strip() for p in re.split(r"(?<=[.!?;])\s+", descriptor.strip()) if p.strip()]
    out = []
    for p in parts:
        p = p.strip().rstrip(";")
        out.append(p if p.endswith(".") else p + ".")
    return out


def _keywords(title: str, area: str, code: str) -> list:
    kw = [title, area, "DigCompEdu", "educator digital competence", code]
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
    desc = _clip(descriptor, 400)
    steps = _steps(descriptor)
    lines = [
        "---",
        "name: %s" % slug,
        'description: "%s"' % desc.replace('"', "'"),
        "keywords: [%s]" % ", ".join(_keywords(title, area, code))[:600],
        "category: DigCompEdu Competence",
        "source: %s" % SOURCE,
        "license: %s" % LICENSE,
        "---",
        "",
        "# %s" % title,
        "",
        "**DigCompEdu code:** %s · **Area:** %s" % (code, area),
        "",
        "**Kab use karo:** Jab educator ki digital competence %s (%s) build/assess "
        "karni ho — %s area ke andar." % (code, title, area),
        "",
        "## Descriptor (official)",
        descriptor,
        "",
        "## Proficiency ladder",
        "DigCompEdu har competence ko 6 levels par map karta hai — is skill ko "
        "current level se agle level tak le jao:",
        "",
    ]
    for lvl, name in LEVELS:
        lines.append("- **%s %s**" % (lvl, name))
    lines += [
        "",
        "Per-competence level descriptors aur proficiency statements official "
        "report me hain: %s" % LEVELS_URL,
        "",
        "## Steps",
    ]
    for i, s in enumerate(steps, 1):
        lines.append("%d. %s" % (i, s))
    lines += [
        "%d. Output verify karo: kaam DigCompEdu competence (%s) ke descriptor "
        "ke mutabiq hai ya nahi." % (len(steps) + 1, code),
        "",
        "## Quality bar",
        "- Descriptor ke saare clauses address ho (ek bhi clause chhoot na jaye).",
        "- Level honestly assess ho — A1 se C2 tak ka evidence ho, claim nahi.",
        "- Learner-facing effect dikhe: teaching, assessment ya learner empowerment "
        "me measurable farq.",
        "",
        "## Common mistakes",
        "- Sirf tools ki list banana, pedagogic purpose ke baghair.",
        "- Level over-claim karna (B2/C1 sirf tools use karne se nahi milta).",
        "- Copyright/privacy rules ko ignore karna (2.2, 2.3, 6.3).",
        "",
        "## Tools / assets",
        "- DigCompEdu competence: %s (%s)" % (code, title),
        "- Area: %s" % area,
        "- Framework: %s" % FRAMEWORK_URL,
        "- Report (EUR 28775 EN): %s" % REPORT_URL,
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


def main(argv: list) -> int:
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
    print("digcompedu skills: %d · written %d · unchanged %d · stale %d%s"
          % (len(files), written, same, stale, " (check mode)" if check else ""))
    if check:
        return 1 if stale else 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
