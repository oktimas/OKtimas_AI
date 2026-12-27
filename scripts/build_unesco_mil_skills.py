# -*- coding: utf-8 -*-
"""Build skills_world/unesco-mil/ — UNESCO Media and Information Literacy
(MIL) broad learning outcomes/competencies as SKILL.md.

Source: the 19 "Broad MIL Learning Outcomes or Competencies" of Table 1,
published in two UNESCO documents that carry the same list:

* "Media and Information Literate Citizens: Think critically, Click Wisely!"
  — Media & Information Literacy Curriculum for Educators & Learners,
  Curriculum and Competency Framework, Part 1, 2nd edition (UNESCO, 2021),
  ISBN 978-92-3-100448-3, CC-BY-SA-3.0-IGO.
  https://unesdoc.unesco.org/ark:/48223/pf0000377068
* "Global Standards for Media and Information Literacy Curricula Development
  Guidelines" (UNESCO, 2022), Section 3.4 / Table 1, which is the finalized
  version of the same 19 outcomes. The descriptors embedded below are quoted
  verbatim from that document:
  https://www.unesco.org/sites/default/files/medias/files/2022/02/Global%20Standards%20for%20Media%20and%20Information%20Literacy%20Curricula%20Development%20Guidelines_EN.pdf

The 6 social values / attitudes (items 20-25 of the same table) are not
competencies and are therefore not turned into separate skills; they are
referenced in each skill's quality bar.

Collections: unesco-mil (19 skills, one per broad MIL competency).
"""
from __future__ import annotations

import hashlib
import os
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
OUT = Path(os.environ.get("OKTIMAS_SKILLS_WORLD_DIR") or (BASE / "skills_world"))
COLL = "unesco-mil"
PREFIX = "unesco-mil"

SOURCE = ("UNESCO Media and Information Literacy Curriculum and Competency Framework "
          "(UNESCO, 2021, ISBN 978-92-3-100448-3) / Global Standards for MIL Curricula "
          "Development Guidelines (UNESCO, 2022) — Table 1")
LICENSE = "CC-BY-SA-3.0-IGO"

CURRICULUM_URL = "https://unesdoc.unesco.org/ark:/48223/pf0000377068"
STANDARDS_URL = ("https://www.unesco.org/sites/default/files/medias/files/2022/02/"
                 "Global%20Standards%20for%20Media%20and%20Information%20Literacy"
                 "%20Curricula%20Development%20Guidelines_EN.pdf")

VALUES = ("Intercultural dialogue · Freedom of expression and information · Tolerance and "
          "respect for the rights and dignity of others · Awareness of self and challenging "
          "one's own beliefs · International human rights standards · Sustainable development, "
          "solidarity, and peace")

# (number, slug_key, title, descriptor)
RECORDS = [
    (1, "recognise-and-articulate-a-need",
     "Recognise and articulate a need for information and communications in personal and civic life",
     "Are able to recognize, determine and articulate the nature, type, role and scope of the content, institutions and digital technology relevant to personal, social and civic needs and interest; can distinguish between their own needs, and the needs, systems and motives of the content service providers."),
    (2, "providers-role-and-functions",
     "Understand the role and functions of providers of information such as libraries, archives, museums, publishers, media, digital communications companies, etc.",
     "Are able to understand the necessity and function of media, information and ICT providers in society, and how these institutions can work to aid sustainable development, human solidarity, and uphold open, transparent and inclusive societies."),
    (3, "conditions-for-provider-functions",
     "Understand the conditions under which relevant providers can carry out their functions",
     "Understand the importance of freedom of expression and the right to information and press freedom; issues of media and digital communications platform ownership; rights-based and open decision-making protocols and technologies; as well as professionalism and ethics; are aware that many providers are profit-driven, which may compromise public good and wellness; and can understand the conditions of use and decide, evaluate, and act accordingly; can recognize where people use digital communications to produce hate speech and/or disinformation and misinformation, know how to counter these by offering positive and verified narratives and strengthening fact-checking skills, and understand the need for digital communications companies to ensure transparent mitigation mechanisms and reporting strategies."),
    (4, "locate-and-assess-content",
     "Locate and assess relevant content relating to personal, educational, political, cultural, religious, and other societal needs",
     "Are able to apply search techniques and locate, as well as assess, information and media content effectively, efficiently and knowledge of the provenance, ranking logic, and data that is derived from generating search results – connecting to social and development issues."),
    (5, "critically-evaluate-content",
     "Critically evaluate content",
     "Can assess, analyse, compare and evaluate content; can identify and debunk conspiracy theories; can also critically evaluate the information providers for authenticity, authority, credibility and current purpose, and weighing up opportunities and potential risks."),
    (6, "protect-from-online-risks",
     "Be able to protect oneself from risks online in relation to software, content, contacts and interaction",
     "Are aware of digital security practices and can apply this knowledge to protect themselves from online risks (identity theft, phishing, spyware, virus infection, invasion of privacy); are aware of threats to personal safety (such as grooming, bullying, potentially harmful advice, profiling, inappropriate age content, illegal content, incitement to harm to human rights, discrimination and violence, infringement of human rights, etc.) and know not to spread or share such content. Know how to demand duty of care from content providers."),
    (7, "analyse-share-organise-store",
     "Analyse, share, organize and store content",
     "Can analyse content using a variety of methods and tools, organize content according to predefined analytical categories suiting their needs and/or resources, and store and share it appropriately."),
    (8, "synthesise-ideas-from-content",
     "Synthesise or operate on the ideas abstracted from content.",
     "Can collate and summarize gathered content. Once gathered, can abstract knowledge resources and use ideas, as well as put into action concepts resulting."),
    (9, "ethical-use-and-communication",
     "Ethically and accountably use information and communicate one's understanding or newly created knowledge to an audience or readership in an appropriate form and medium.",
     "Communicate and use content and knowledge in an ethical and effective manner; also able to select the most appropriate form and method depending on the needs of the audience."),
    (10, "ict-skills-for-content-production",
     "Be able to apply ICT skills to use software, to process information and produce content",
     "Have the ability to use ICT to seek, evaluate and create content, and has the requisite ICT skills to engage in generating and distributing content."),
    (11, "ict-for-innovation-and-entrepreneurship",
     "Be able to apply ICT skills to create products and services of societal or commercial value thus fostering innovation and entrepreneurship",
     "Have the ability and requisite skills to create content and other services for entrepreneurial enterprises, thereby engaging in the knowledge economy."),
    (12, "critical-use-of-ict",
     "Be able to use ICT with critical capacities",
     "Are able to transcend the basic use of ICTs, to understand the development of ICTs – i.e., the processes, mechanisms and conditions of ICT development, its ownership, control and path dependencies."),
    (13, "engage-as-active-global-citizens",
     "Engage with content providers as active and global citizens",
     "Understand how to actively engage institutions and individuals in promoting rights-based, open, accessible and multi-stakeholder governance, and human solidarity, as regards the roles of libraries, archives, museums, media and digital communications companies."),
    (14, "manage-privacy",
     "Manage privacy online and offline",
     "Understand the need for and value of personal privacy rights online and offline for the full development of one's personality, and for protection of one's rights, while respecting the rights of others; can demand these rights in the face of interferences; have awareness of the commodification and monetization of personal profiles and information; are able to adjust privacy settings/levels; can address the balance of privacy and transparency, freedom of expression and access to information; ethically use the personal information of others and respect the privacy of others."),
    (15, "games-and-ai-interaction",
     "Manage interactions with games, including when Artificial Intelligence (AI) is used within them.",
     "Understand the benefits and risks of games for learning and sustainable development; understand when freedoms may be compromised when interacting with games; engage in promoting the development of games; know how to advocate for transparency and audits of AI and games; monitor the links between privacy and interaction with AI and games; are aware of issues of addiction and negative stereotyping with regard to gaming."),
    (16, "engage-for-rights-and-equality",
     "Engage with all content and communication services to promote access to information, freedom of expression, intercultural dialogue and interreligious dialogue, democratic participation, and gender equality, and to advocate against all forms of inequality, intolerance, and discrimination.",
     "Are aware of the value of social participation through engaging with content services in terms of access to information, the right to expression, freedom of opinion (without engaging in hate speech), intercultural dialogue, participating in democratic discourse and promoting peace through various means in an ethically aware manner."),
    (17, "mil-for-other-literacies",
     "Applying media and information literacy to other forms of literacy",
     "Understand how to integrate critical thinking competencies in addressing health literacy, financial literacy, science literacy, intercultural literacy and other forms of social literacy."),
    (18, "mil-for-problem-solving",
     "Applying media and information literacy for problem-solving and collaboration",
     "Recognize life's opportunities and challenges as intersecting with communications; understand how to connect with others physically and through technology and media to combine information and knowledge to develop ideas and solve problems."),
    (19, "respond-to-hate-speech",
     "Know how to recognize and respond to hate speech and content designed to promote violent extremism.",
     "Understand how content can mitigate or propagate hate and violent extremism; is able to identify discrimination or hate content and know what steps to take when one encounters such content."),
]


def _slug(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", str(text).casefold()).strip("-")
    return s[:48] or "competence"


def _clip(text: str, limit: int = 400) -> str:
    """Trim to <= limit on a sentence/word boundary (never mid-word)."""
    text = " ".join(str(text).split())
    if len(text) <= limit:
        return text
    cut = text[:limit]
    end = max(cut.rfind(". "), cut.rfind("; "), cut.rfind(", "))
    if end >= limit // 2:
        trimmed = cut[:end + 1].rstrip()
        if not trimmed.endswith("."):
            trimmed = (trimmed.rstrip(";,:").rstrip() + "…") if trimmed else trimmed
        return trimmed
    sp = cut.rfind(" ")
    return (cut[:sp] if sp > 0 else cut).rstrip(" ,;:-") + "…"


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


def _keywords(number: int, title: str) -> list:
    kw = [title, "MIL", "media literacy", "information literacy", "UNESCO", "competency %d" % number]
    kw += re.findall(r"[A-Za-z][A-Za-z\-]{3,}", title)
    seen, out = set(), []
    for k in kw:
        k = " ".join(str(k).replace(",", " ").split())
        if k and k.casefold() not in seen:
            seen.add(k.casefold())
            out.append(k)
    return out


def _render(rec, slug) -> str:
    number, _key, title, descriptor = rec
    desc = _clip(descriptor, 400)
    steps = _steps(descriptor)
    lines = [
        "---",
        "name: %s" % slug,
        'description: "%s"' % desc.replace('"', "'"),
        "keywords: [%s]" % ", ".join(_keywords(number, title))[:600],
        "category: UNESCO MIL Competency",
        "source: %s" % SOURCE,
        "license: %s" % LICENSE,
        "---",
        "",
        "# %s" % title,
        "",
        "**MIL competency:** %d of 19 · **Table:** Broad MIL learning outcomes or competencies "
        "(Table 1)" % number,
        "",
        "**Kab use karo:** Jab media & information literacy ka kaam ho — kisi MIL "
        "competency (%d/19) ko assess, teach, ya apply karna ho: content providers, "
        "information needs, critical evaluation, privacy, AI/games, hate speech, ya "
        "MIL ko doosri literacies par apply karna." % number,
        "",
        "## Descriptor (official, verbatim)",
        descriptor,
        "",
        "## Steps",
    ]
    for i, s in enumerate(steps, 1):
        lines.append("%d. %s" % (i, s))
    lines += [
        "%d. Output verify karo: kaam MIL competency %d/19 ke descriptor se match karta "
        "hai ya nahi (evidence ke saath)." % (len(steps) + 1, number),
        "",
        "## Quality bar",
        "- Descriptor ke saare clauses address ho — sirf ek part par focus kar ke baaki "
        "chhoot na jaye.",
        "- MIL ke teen pillars (information literacy, media literacy, digital literacy) "
        "ka relation consider ho.",
        "- Table 1 ke 6 social values / attitudes me se relevant value explicitly note ho.",
        "- Real content example (news item, ad, post, game, AI output) par apply kar ke "
        "verify karo.",
        "",
        "## Common mistakes",
        "- MIL ko sirf 'internet safety' ya sirf 'fact-checking' samajh lena — framework "
        "zyada wide hai.",
        "- Providers ko neutral maan lena bina ownership, business model aur governance "
        "dekhe.",
        "- Privacy aur hate speech ko baad me add karna (design phase me hi embed karo).",
        "",
        "## Tools / assets",
        "- MIL competency: %d/19 — %s" % (number, title),
        "- Values / attitudes to consider: %s" % VALUES,
        "- Curriculum (CC-BY-SA-3.0-IGO): %s" % CURRICULUM_URL,
        "- Global Standards, Table 1: %s" % STANDARDS_URL,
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
        number, key = rec[0], rec[1]
        slug = _unique_slug(key, seen, fresh, str(number))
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
    print("unesco-mil skills: %d · written %d · unchanged %d · stale %d%s"
          % (len(files), written, same, stale, " (check mode)" if check else ""))
    if check:
        return 1 if stale else 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
