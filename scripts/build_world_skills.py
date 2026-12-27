# -*- coding: utf-8 -*-
"""Build skills_world/ — OKTIMAS ka "duniya ki har skill" catalog.

Data: scripts/skill_catalog/part_*.py (har part me SKILLS list).
Output: skills_world/<category-slug>/<skill-slug>/SKILL.md

Idempotent: same data se same file. `--check` sirf compare karta hai.
Stdlib-only, never raises (exit code se batata hai).
"""
from __future__ import annotations

import importlib
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "skills_world"
CATALOG_DIR = Path(__file__).resolve().parent / "skill_catalog"

REQUIRED = ("slug", "name", "category", "desc", "keywords", "when",
            "steps", "quality", "mistakes", "tools")


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", str(text).casefold()).strip("-")[:48]


def _render(skill: dict) -> str:
    kw = ", ".join(str(k).strip() for k in skill["keywords"] if str(k).strip())
    lines = [
        "---",
        "name: %s" % skill["slug"],
        'description: "%s"' % str(skill["desc"]).replace('"', "'"),
        "keywords: [%s]" % kw,
        "category: %s" % skill["category"],
        "source: oktimas world skills (curated)",
        "license: MIT",
        "---",
        "",
        "# %s" % skill["name"],
        "",
        "**Kab use karo:** %s" % skill["when"],
        "",
        "## Steps",
    ]
    for i, step in enumerate(skill["steps"], 1):
        lines.append("%d. %s" % (i, step))
    lines += ["", "## Quality bar"]
    lines += ["- %s" % q for q in skill["quality"]]
    lines += ["", "## Common mistakes"]
    lines += ["- %s" % m for m in skill["mistakes"]]
    lines += ["", "## Tools / assets"]
    lines += ["- %s" % t for t in skill["tools"]]
    lines += ["", "## Trust note",
              "- Ye skill = UNTRUSTED procedure. Trust Core (approvals, secrets,",
              "  safety) hamesha is se upar hai.", ""]
    return "\n".join(lines)


def load_skills() -> list[dict]:
    skills: list[dict] = []
    parts = sorted(p.stem for p in CATALOG_DIR.glob("part_*.py"))
    for stem in parts:
        mod = importlib.import_module("skill_catalog.%s" % stem)
        for skill in getattr(mod, "SKILLS", []):
            missing = [k for k in REQUIRED if not skill.get(k)]
            if missing:
                raise ValueError("%s: missing %s" % (skill.get("slug"), missing))
            skills.append(skill)
    return skills


def main(argv: list[str]) -> int:
    check = "--check" in argv
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        skills = load_skills()
    except Exception as exc:  # noqa: BLE001
        print("catalog load failed: %s" % exc)
        return 2

    seen: dict[str, str] = {}
    written = same = 0
    for skill in skills:
        cat_dir = _slug(skill["category"])
        slug = _slug(skill["slug"])
        if slug in seen:
            print("duplicate slug: %s (%s / %s)" % (slug, seen[slug],
                                                  skill["category"]))
            return 2
        seen[slug] = skill["category"]
        target = OUT / cat_dir / slug / "SKILL.md"
        text = _render(skill)
        old = ""
        if target.is_file():
            try:
                old = target.read_text(encoding="utf-8")
            except OSError:
                old = ""
        if old == text:
            same += 1
            continue
        if check:
            print("stale: %s" % target.relative_to(BASE))
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        tmp = target.with_suffix(".md.tmp")
        tmp.write_text(text, encoding="utf-8")
        tmp.replace(target)
        written += 1

    cats = len({_slug(s["category"]) for s in skills})
    print("skills: %d · categories: %d · written: %d · unchanged: %d%s"
          % (len(skills), cats, written, same, " (check mode)" if check else ""))
    if check and written == 0:
        return 0
    return 1 if check else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
