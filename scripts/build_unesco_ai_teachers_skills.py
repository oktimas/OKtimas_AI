# -*- coding: utf-8 -*-
"""Build skills_world/unesco-ai-teachers/ — UNESCO AI Competency Framework
for Teachers (AI CFT) competencies as SKILL.md.

Source: "AI competency framework for teachers" (UNESCO, 2024), CC-BY-SA-3.0
IGO (UNESCO publications). The 15 competency blocks (5 aspects x 3
progression levels) and their descriptors are taken from Chapter 3/4 of
the framework (Tables 1-4). Descriptors marked "(paraphrased)" are condensed
from the framework's curricular goals/competency descriptions rather than
verbatim.

Collections: unesco-ai-teachers (15 skills, one per competency block).
"""
from __future__ import annotations

import hashlib
import os
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
OUT = Path(os.environ.get("OKTIMAS_SKILLS_WORLD_DIR") or (BASE / "skills_world"))
COLL = "unesco-ai-teachers"
PREFIX = "unesco-ai-teacher"

SOURCE = "UNESCO AI Competency Framework for Teachers (UNESCO, 2024)"
LICENSE = "CC-BY-SA-3.0-IGO"

# (code, area/aspect, level, title, descriptor)
RECORDS = [
    ("1.1", "Human-centred mindset", "Acquire", "Human agency",
     "Teachers have a critical understanding that AI is human-led, and that corporate and individual decisions of AI creators have a profound impact on human autonomy and rights; they are aware of the importance of human agency when evaluating and using AI tools. (paraphrased from framework competency description)"),
    ("1.2", "Human-centred mindset", "Deepen", "Human accountability",
     "Teachers can demonstrate both a deepened understanding of human accountability and human determination in the proper deployment and use of AI, as well as a critical capacity to assess AI's capabilities in facilitating human-AI decision loops and overhyped claims on using AI to substitute humans in high-stakes decisions in education. (paraphrased from framework competency description)"),
    ("1.3", "Human-centred mindset", "Create", "Social responsibility",
     "Teachers can demonstrate a deepened understanding of the social responsibility that comes with the use of AI in education, and are able to advocate for and act on the ethical and inclusive use of AI to promote sustainable development. (paraphrased from framework competency description)"),
    ("2.1", "Ethics of AI", "Acquire", "Ethical principles",
     "Teachers develop an understanding of the ethical principles surrounding AI and human rights, including fairness, accountability, transparency, privacy, safety and inclusion, and internalize them in their teaching practice. (paraphrased from framework competency description)"),
    ("2.2", "Ethics of AI", "Deepen", "Safe and responsible use",
     "Teachers can facilitate the safe and responsible use of AI in education, analysing and applying ethical principles, regulations and standards to evaluate AI tools and their impact on learners. (paraphrased from framework competency description)"),
    ("2.3", "Ethics of AI", "Create", "Co-creating ethical rules",
     "Teachers can foster inquiry into ethics by design, critically apply ethical principles in AI development, and co-create local ethical rules and guidelines for AI use in education. (paraphrased from framework competency description)"),
    ("3.1", "AI foundations and applications", "Acquire", "Basic AI techniques and applications",
     "Teachers acquire basic conceptual knowledge on AI, including the definition of AI, basic knowledge of how AI is developed from data and algorithms, and how AI tools process data to generate outputs. (paraphrased from framework competency description)"),
    ("3.2", "AI foundations and applications", "Deepen", "Application skills",
     "Teachers deepen their understanding of AI operations (symbolic, predictive and generative) and develop practical skills to operate, evaluate and integrate AI tools into teaching and learning. (paraphrased from framework competency description)"),
    ("3.3", "AI foundations and applications", "Create", "Creating with AI",
     "Teachers demonstrate the ability to create with AI, designing and customizing AI-based solutions and resources for educational contexts. (paraphrased from framework competency description)"),
    ("4.1", "AI pedagogy", "Acquire", "AI-assisted teaching",
     "Teachers are able to identify and leverage the pedagogical benefits of AI tools to facilitate subject-specific lesson planning, teaching and learning. (paraphrased from framework competency description)"),
    ("4.2", "AI pedagogy", "Deepen", "AI-pedagogy integration",
     "Teachers are able to design and organize learning strategies and activities enhanced by AI, deepening understanding of AI's role in pedagogy and capacity to apply it. (paraphrased from framework competency description)"),
    ("4.3", "AI pedagogy", "Create", "AI-enhanced pedagogical innovation",
     "Teachers inspire ideas on possible scenarios where AI is used for educational innovation and are able to transform pedagogical practice through AI. (paraphrased from framework competency description)"),
    ("5.1", "AI for professional development", "Acquire", "Enabling lifelong professional learning",
     "Teachers build awareness of AI tools that can support their own professional development, self-assessment and reflective practice in the AI era. (paraphrased from framework competency description)"),
    ("5.2", "AI for professional development", "Deepen", "AI to enhance organizational learning",
     "Teachers use AI to enhance organizational learning, professional collaboration and knowledge sharing within their educational community. (paraphrased from framework competency description)"),
    ("5.3", "AI for professional development", "Create", "AI to support professional transformation",
     "Teachers use AI to support professional transformation, leading and innovating in the use of AI for teaching and learning. (paraphrased from framework competency description)"),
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
    kw = [title, area, "UNESCO", "AI", code, "teacher"]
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
        "category: UNESCO AI Competency (Teacher)",
        "source: %s" % SOURCE,
        "license: %s" % LICENSE,
        "---",
        "",
        "# %s" % title,
        "",
        "**UNESCO AI CFT code:** %s · **Aspect:** %s · **Level:** %s" % (code, area, level),
        "",
        "**Kab use karo:** Jab teacher AI competency %s (%s) develop karni ho — "
        "human-centred mindset, ethics of AI, AI foundations, AI pedagogy, ya "
        "AI for professional development." % (code, title),
        "",
        "## Descriptor",
        descriptor,
        "",
        "## Steps",
    ]
    for i, s in enumerate(steps, 1):
        lines.append("%d. %s" % (i, s))
    lines += [
        "%d. Output verify karo: kaam UNESCO AI CFT competency (%s) ke mutabiq hai ya nahi." % (len(steps) + 1, code),
        "",
        "## Quality bar",
        "- Descriptor ke main aspects (knowledge, skills, values) cover ho.",
        "- 5 aspects x 3 levels (Acquire/Deepen/Create) ka interrelation consider ho.",
        "- Real-world AI education scenario (teacher training) me apply kar ke verify karo.",
        "",
        "## Common mistakes",
        "- AI ko sirf technical skill samajh kar human-centred mindset skip karna.",
        "- Ethics by design ko baad me add karna (design phase me hi embed karo).",
        "",
        "## Tools / assets",
        "- UNESCO AI CFT competency: %s (%s)" % (code, title),
        "- Aspect: %s · Level: %s" % (area, level),
        "- Reference: https://www.unesco.org/en/articles/ai-competency-framework-teachers",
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
    print("unesco-ai-teachers skills: %d · written %d · unchanged %d · stale %d%s"
          % (len(files), written, same, stale, " (check mode)" if check else ""))
    if check:
        return 1 if stale else 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
