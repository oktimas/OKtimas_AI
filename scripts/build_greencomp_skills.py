# -*- coding: utf-8 -*-
"""Build skills_world/greencomp/ — GreenComp competences as SKILL.md.

Source: "GreenComp: The European Sustainability Competence Framework" (European
Commission, Joint Research Centre, 2022), CC-BY-4.0. The 12 competences and
their descriptors are taken verbatim from Table 1 of the report.
"""
from __future__ import annotations

import hashlib
import os
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
OUT = Path(os.environ.get("OKTIMAS_SKILLS_WORLD_DIR") or (BASE / "skills_world"))
COLL = "greencomp"
PREFIX = "greencomp"

SOURCE = "GreenComp (European Commission, JRC, 2022) — European Sustainability Competence Framework"
LICENSE = "CC-BY-4.0"

# (code, area, title, descriptor)
RECORDS = [
    ("1.1", "Embodying sustainability values", "Valuing sustainability",
     "To reflect on personal values; identify and explain how values vary among people and over time, while critically evaluating how they align with sustainability values."),
    ("1.2", "Embodying sustainability values", "Supporting fairness",
     "To support equity and justice for current and future generations and learn from previous generations for sustainability."),
    ("1.3", "Embodying sustainability values", "Promoting nature",
     "To acknowledge that humans are part of nature; and to respect the needs and rights of other species and of nature itself in order to restore and regenerate healthy and resilient ecosystems."),
    ("2.1", "Embracing complexity in sustainability", "Systems thinking",
     "To approach a sustainability problem from all sides; to consider time, space and context in order to understand how elements interact within and between systems."),
    ("2.2", "Embracing complexity in sustainability", "Critical thinking",
     "To assess information and arguments, identify assumptions, challenge the status quo, and reflect on how personal, social and cultural backgrounds influence thinking and conclusions."),
    ("2.3", "Embracing complexity in sustainability", "Problem framing",
     "To formulate current or potential challenges as a sustainability problem in terms of difficulty, people involved, time and geographical scope, in order to identify suitable approaches to anticipating and preventing problems, and to mitigating and adapting to already existing problems."),
    ("3.1", "Envisioning sustainable futures", "Futures literacy",
     "To envision alternative sustainable futures by imagining and developing alternative scenarios and identifying the steps needed to achieve a preferred sustainable future."),
    ("3.2", "Envisioning sustainable futures", "Adaptability",
     "To manage transitions and challenges in complex sustainability situations and make decisions related to the future in the face of uncertainty, ambiguity and risk."),
    ("3.3", "Envisioning sustainable futures", "Exploratory thinking",
     "To adopt a relational way of thinking by exploring and linking different disciplines, using creativity and experimentation with novel ideas or methods."),
    ("4.1", "Acting for sustainability", "Political agency",
     "To navigate the political system, identify political responsibility and accountability for unsustainable behaviour, and demand effective policies for sustainability."),
    ("4.2", "Acting for sustainability", "Collective action",
     "To act for change in collaboration with others."),
    ("4.3", "Acting for sustainability", "Individual initiative",
     "To identify own potential for sustainability and to actively contribute to improving prospects for the community and the planet."),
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
    kw = [title, area, "GreenComp", code]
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
        "category: GreenComp Competence",
        "source: %s" % SOURCE,
        "license: %s" % LICENSE,
        "---",
        "",
        "# %s" % title,
        "",
        "**GreenComp code:** %s · **Area:** %s" % (code, area),
        "",
        "**Kab use karo:** Jab sustainability competence %s (%s) develop karni ho — "
        "values, complexity, futures, ya action." % (code, title),
        "",
        "## Descriptor",
        descriptor,
        "",
        "## Steps",
    ]
    for i, s in enumerate(steps, 1):
        lines.append("%d. %s" % (i, s))
    lines += [
        "%d. Output verify karo: kaam GreenComp competence (%s) ke mutabiq hai ya nahi." % (len(steps) + 1, code),
        "",
        "## Quality bar",
        "- Descriptor ke main aspects cover ho.",
        "- 4 areas ke interrelation consider ho.",
        "- Real-world sustainability scenario me apply kar ke verify karo.",
        "",
        "## Common mistakes",
        "- Single competence ko isolated treat karna.",
        "- Planetary boundaries ignore karna.",
        "",
        "## Tools / assets",
        "- GreenComp competence: %s (%s)" % (code, title),
        "- Area: %s" % area,
        "- Reference: https://joint-research-centre.ec.europa.eu/greencomp",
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
    print("greencomp skills: %d · written %d · unchanged %d · stale %d%s"
          % (len(files), written, same, stale, " (check mode)" if check else ""))
    if check:
        return 1 if stale else 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
