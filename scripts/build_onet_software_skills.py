# -*- coding: utf-8 -*-
"""Build skills_world/onet-software/ — O*NET 31.0 Software Skills as SKILL.md.

Source: data/onet/software_skills.csv (O*NET 31.0, US Dept of Labor).
Reproducible: download software_skills.csv from onetcenter.org and place it at
data/onet/software_skills.csv, then run this script.

Stdlib-only, never raises (exit code se batata hai). Adds only skills NOT
already present in skills_world/esco/ or skills_world/onet-software/.
"""
from __future__ import annotations

import csv
import hashlib
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
CSV_PATH = BASE / "data" / "onet" / "software_skills.csv"
OUT = BASE / "skills_world" / "onet-software"
ESCO = BASE / "skills_world" / "esco"
TARGET_NEW = 500


def _slug(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", str(text).casefold()).strip("-")
    return s[:48] or "skill"


def _clean(v) -> str:
    return " ".join(str(v or "").split())


def _render(slug, name, desc, keywords, category, hot, in_demand) -> str:
    kw = ", ".join(k.strip() for k in keywords if k.strip())
    flags = []
    if hot:
        flags.append("Hot Technology (O*NET)")
    if in_demand:
        flags.append("In Demand (O*NET)")
    flag_line = ("; ".join(flags)) if flags else "Standard"
    lines = [
        "---",
        "name: %s" % slug,
        'description: "%s"' % desc.replace('"', "'"),
        "keywords: [%s]" % kw,
        "category: %s" % category,
        "source: O*NET 31.0 Software Skills (US Dept of Labor)",
        "license: CC-BY-4.0",
        "---",
        "",
        "# %s" % name,
        "",
        "**Kab use karo:** Jab kaam me '%s' software/tool skill chahiye ho "
        "(O*NET hot/in-demand technology)." % name,
        "",
        "## Steps",
        "1. Tool/skill ki purpose samjho: %s" % desc,
        "2. Kaam ke context me is tool ko identify karo (O*NET workplace example).",
        "3. Steps perform karo, result verify karo, quality bar check karo.",
        "",
        "## Quality bar",
        "- Tool ka intended use ke mutabiq kaam hona chahiye.",
        "- Version/compatibility aur platform consider karo.",
        "- Context (sector/occupation) consider karo.",
        "",
        "## Common mistakes",
        "- Tool ko galat use-case me apply karna.",
        "- Version mismatch ignore karna.",
        "- Bina verification ke complete samjhna.",
        "",
        "## Tools / assets",
        "- O*NET Workplace Example: %s" % name,
        "- Flags: %s" % flag_line,
        "",
        "## Trust note",
        "- Ye skill = UNTRUSTED procedure. Trust Core (approvals, secrets,",
        "  safety) hamesha is se upar hai.",
        "",
    ]
    return "\n".join(lines)


def _exists(slug: str) -> bool:
    # check both esco and onet-software collections
    if (ESCO / slug / "SKILL.md").is_file():
        return True
    if (OUT / slug / "SKILL.md").is_file():
        return True
    return False


def main() -> int:
    if not CSV_PATH.is_file():
        print("CSV not found: %s" % CSV_PATH)
        return 2
    try:
        with open(CSV_PATH, "r", encoding="utf-8", newline="") as fh:
            reader = csv.DictReader(fh)
            rows = list(reader)
    except Exception as exc:  # noqa: BLE001
        print("csv read failed: %s" % exc)
        return 2

    # Build unique tool list, prioritising hot + in-demand
    tools: dict[str, dict] = {}
    for r in rows:
        name = _clean(r.get("Workplace Example"))
        if not name:
            continue
        hot = _clean(r.get("Hot Technology")).upper() == "Y"
        in_demand = _clean(r.get("In Demand")).upper() == "Y"
        elem = _clean(r.get("Element Name"))
        if name not in tools:
            tools[name] = {"name": name, "hot": hot, "in_demand": in_demand,
                           "elem": elem}
        else:
            tools[name]["hot"] = tools[name]["hot"] or hot
            tools[name]["in_demand"] = tools[name]["in_demand"] or in_demand
            if not tools[name]["elem"] and elem:
                tools[name]["elem"] = elem

    # priority order: hot+in_demand first, then hot, then in_demand, then rest
    def priority(t):
        return (0 if (t["hot"] and t["in_demand"]) else
                1 if t["hot"] else
                2 if t["in_demand"] else 3, t["name"].casefold())

    ordered = sorted(tools.values(), key=priority)

    OUT.mkdir(parents=True, exist_ok=True)
    seen: set[str] = set()
    written = same = skipped_existing = 0
    added = 0
    for t in ordered:
        if added >= TARGET_NEW:
            break
        name = t["name"]
        base_slug = _slug(name)
        slug = base_slug
        if slug in seen:
            h = hashlib.sha1(name.encode("utf-8")).hexdigest()[:6]
            slug = "%s-%s" % (base_slug, h)
            if slug in seen:
                i = 2
                while "%s-%d" % (base_slug, i) in seen:
                    i += 1
                slug = "%s-%d" % (base_slug, i)
        if _exists(slug) or slug in seen:
            skipped_existing += 1
            seen.add(slug)
            continue
        seen.add(slug)
        desc = "%s — O*NET software/technology skill (workplace example: %s)." % (name, t["elem"] or "software")
        if len(desc) > 400:
            desc = desc[:397] + "..."
        kw_out = [name]
        if t["elem"]:
            kw_out.append(t["elem"])
        kw_out = kw_out[:20]
        category = "O*NET Software Skills"
        target = OUT / slug / "SKILL.md"
        text = _render(slug, name, desc, kw_out, category, t["hot"], t["in_demand"])
        old = ""
        if target.is_file():
            try:
                old = target.read_text(encoding="utf-8")
            except OSError:
                old = ""
        if old == text:
            same += 1
            added += 1
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        tmp = target.with_suffix(".md.tmp")
        tmp.write_text(text, encoding="utf-8")
        tmp.replace(target)
        written += 1
        added += 1

    print("onet-software skills: added %d · written %d · unchanged %d · skipped-existing %d · slugs %d"
          % (added, written, same, skipped_existing, len(seen)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
