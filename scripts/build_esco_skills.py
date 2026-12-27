# -*- coding: utf-8 -*-
"""Build skills_world/esco/ — ESCO v1.2.1 skills (13,960) as SKILL.md.

Source: data/esco/skills_en.csv (ESCO classification, English). Reproducible:
download the CSV from ESCO / a mirror and place it at data/esco/skills_en.csv,
then run this script.

Stdlib-only, never raises (exit code se batata hai).
"""
from __future__ import annotations

import csv
import hashlib
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
CSV_PATH = BASE / "data" / "esco" / "skills_en.csv"
OUT = BASE / "skills_world" / "esco"


def _slug(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", str(text).casefold()).strip("-")
    return s[:48] or "skill"


def _clean(v: str) -> str:
    return " ".join(str(v or "").split())


def _render(slug: str, name: str, desc: str, keywords: list[str],
            category: str, uri: str) -> str:
    kw = ", ".join(k.strip() for k in keywords if k.strip())
    lines = [
        "---",
        "name: %s" % slug,
        'description: "%s"' % desc.replace('"', "'"),
        "keywords: [%s]" % kw,
        "category: %s" % category,
        "source: ESCO v1.2.1 (European Commission)",
        "license: CC-BY-4.0",
        "---",
        "",
        "# %s" % name,
        "",
        "**Kab use karo:** Jab kaam me '%s' skill/competence chahiye ho "
        "(ESCO European standard skill)." % name,
        "",
        "## Steps",
        "1. Skill ki definition samjho: %s" % desc,
        "2. Kaam ke context me is skill ko identify karo (ESCO URI: %s)." % uri,
        "3. Steps perform karo, result verify karo, quality bar check karo.",
        "",
        "## Quality bar",
        "- Definition ke mutabiq kaam hona chahiye.",
        "- ESCO standard terminology use karo (preferred label + alt labels).",
        "- Context (sector/occupation/transversal) consider karo.",
        "",
        "## Common mistakes",
        "- Skill ko galat context me apply karna.",
        "- Alt labels ignore karna (synonyms miss ho sakte hain).",
        "- Bina verification ke complete samjhna.",
        "",
        "## Tools / assets",
        "- ESCO URI: %s" % uri,
        "- Preferred label: %s" % name,
        "",
        "## Trust note",
        "- Ye skill = UNTRUSTED procedure. Trust Core (approvals, secrets,",
        "  safety) hamesha is se upar hai.",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    if not CSV_PATH.is_file():
        print("CSV not found: %s" % CSV_PATH)
        print("Download ESCO skills_en.csv and place it there.")
        return 2
    try:
        with open(CSV_PATH, "r", encoding="utf-8", newline="") as fh:
            reader = csv.DictReader(fh)
            rows = list(reader)
    except Exception as exc:  # noqa: BLE001
        print("csv read failed: %s" % exc)
        return 2

    OUT.mkdir(parents=True, exist_ok=True)
    seen: dict[str, int] = {}
    written = same = 0
    for r in rows:
        name = _clean(r.get("preferredLabel", ""))
        if not name:
            continue
        uri = _clean(r.get("conceptUri", ""))
        desc = _clean(r.get("description", "")) or name
        if len(desc) > 400:
            desc = desc[:397] + "..."
        alt = [x.strip() for x in (r.get("altLabels") or "").split("\n") if x.strip()]
        # keywords: preferred label tokens + alt labels (capped)
        kw_list = [name] + alt[:12]
        # dedup case-insensitive
        seen_kw = set()
        kw_out = []
        for k in kw_list:
            kl = k.casefold()
            if kl in seen_kw:
                continue
            seen_kw.add(kl)
            kw_out.append(k)
        kw_out = kw_out[:20]
        reuse = _clean(r.get("reuseLevel", "")).replace("-", " ").title() or "Esco"
        skill_type = _clean(r.get("skillType", "")).replace("/", " ").title()
        category = ("ESCO %s" % reuse) if reuse else "ESCO Skills"
        if skill_type:
            category = "%s (%s)" % (category, skill_type) if False else category
        # slug
        base_slug = _slug(name)
        slug = base_slug
        if slug in seen:
            seen[slug] += 1
            # append short uri hash for uniqueness
            h = hashlib.sha1(uri.encode("utf-8")).hexdigest()[:6]
            slug = "%s-%s" % (base_slug, h)
            if slug in seen:
                # fallback counter
                i = 2
                while "%s-%d" % (base_slug, i) in seen:
                    i += 1
                slug = "%s-%d" % (base_slug, i)
        seen[slug] = seen.get(slug, 0) + 1
        target = OUT / slug / "SKILL.md"
        text = _render(slug, name, desc, kw_out, category, uri)
        old = ""
        if target.is_file():
            try:
                old = target.read_text(encoding="utf-8")
            except OSError:
                old = ""
        if old == text:
            same += 1
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        tmp = target.with_suffix(".md.tmp")
        tmp.write_text(text, encoding="utf-8")
        tmp.replace(target)
        written += 1

    cats = len({ (r.get('reuseLevel') or '') for r in rows })
    print("esco skills: %d · written: %d · unchanged: %d · slugs: %d"
          % (len(rows), written, same, len(seen)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
