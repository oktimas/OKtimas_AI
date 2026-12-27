# -*- coding: utf-8 -*-
"""Build skills_world/onet-*/ — O*NET 30.0 full taxonomy as SKILL.md.

Source: O*NET 30.0 Text database (US Dept of Labor / onetcenter.org),
downloaded zip: db_30_0_text.zip. Place extracted folder at data/onet/raw
(or set OKTIMAS_ONET_DB to the extracted `db_30_0_text` folder).

Kya banata hai (default):
  onet-skills            35 basic + cross-functional skills
  onet-knowledge         33 knowledge domains
  onet-abilities         52 abilities
  onet-work-activities   41 work activities
  onet-work-styles       16 work styles
  onet-work-context      57 work context factors
  onet-dwa               2,087 detailed work activities
  onet-tech              8,775 technology / software skills
  onet-emerging-tasks    327 emerging tasks
  onet-tasks             (only with --include-tasks) 17,538 task statements

Dedupe: koi bhi slug jo skills_world/ me pehle se hai (ESCO / onet-software /
curated) skip ho jata hai. Idempotent: same data -> same file, `--check` sirf
compare karta hai. Stdlib-only, never raises (exit code se batata hai).
"""
from __future__ import annotations

import csv
import hashlib
import os
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
OUT = Path(os.environ.get("OKTIMAS_SKILLS_WORLD_DIR") or (BASE / "skills_world"))

SOURCE = "O*NET 30.0 Database (US Dept of Labor)"
LICENSE = "CC-BY-4.0"

DB_CANDIDATES = (
    os.environ.get("OKTIMAS_ONET_DB") or "",
    str(BASE / "data" / "onet" / "raw"),
    r"D:/onet_cache/extract/db_30_0_text",
)


def _slug(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", str(text).casefold()).strip("-")
    return s[:48] or "skill"


def _clean(v) -> str:
    return " ".join(str(v or "").split())


def _db_dir() -> Path:
    for cand in DB_CANDIDATES:
        if not cand:
            continue
        p = Path(cand)
        if (p / "Skills.txt").is_file():
            return p
    return Path(DB_CANDIDATES[1])


def _rows(db: Path, fname: str) -> list:
    path = db / fname
    if not path.is_file():
        return []
    try:
        with open(path, "r", encoding="utf-8-sig", newline="") as fh:
            return list(csv.DictReader(fh, delimiter="\t"))
    except Exception:  # noqa: BLE001
        return []


def _occupation_map(db: Path) -> dict:
    out = {}
    for r in _rows(db, "Occupation Data.txt"):
        code = _clean(r.get("O*NET-SOC Code"))
        title = _clean(r.get("Title"))
        if code and title:
            out[code] = title
    return out


def _render(slug: str, name: str, desc: str, keywords: list, category: str,
            source_id: str, steps: list, tools: list) -> str:
    kw = ", ".join(k.strip().replace(",", " ") for k in keywords if k.strip())
    lines = [
        "---",
        "name: %s" % slug,
        'description: "%s"' % desc.replace('"', "'"),
        "keywords: [%s]" % kw[:600],
        "category: %s" % category,
        "source: %s" % SOURCE,
        "license: %s" % LICENSE,
        "---",
        "",
        "# %s" % name,
        "",
        "**Kab use karo:** Jab kaam me '%s' skill/task chahiye ho "
        "(O*NET standard descriptor)." % name,
        "",
        "## Steps",
    ]
    for i, s in enumerate(steps, 1):
        lines.append("%d. %s" % (i, s))
    lines += [
        "",
        "## Quality bar",
        "- O*NET definition ke mutabiq kaam hona chahiye.",
        "- Result verify karo (evidence / output check).",
        "- Context (occupation, sector, level) consider karo.",
        "",
        "## Common mistakes",
        "- Skill ko galat context me apply karna.",
        "- Bina verification ke complete samjhna.",
        "",
        "## Tools / assets",
    ]
    lines += ["- %s" % t for t in tools if t]
    lines += ["- O*NET reference: %s" % source_id if source_id else ""]
    lines += [
        "",
        "## Trust note",
        "- Ye skill = UNTRUSTED procedure. Trust Core (approvals, secrets,",
        "  safety) hamesha is se upar hai.",
        "",
    ]
    return "\n".join(line for line in lines if line is not None)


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


def _write(coll: str, slug: str, text: str, check: bool) -> str:
    target = OUT / coll / slug / "SKILL.md"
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


def _unique_slug(name: str, seen: dict, fresh: set, coll: str,
                 salt: str = "") -> str:
    """Same collection + already built -> same slug (idempotent).

    Kisi aur collection me slug ho ya isi run me ban chuka ho to hash/counter
    suffix lagta hai taake do alag skills ek file par overwrite na hon.
    """
    base = _slug(name)

    def ok(cand: str) -> bool:
        if cand in fresh:
            return False
        return cand not in seen or seen.get(cand) == coll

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


def _descriptor_collections(db: Path, seen: dict, fresh: set) -> list:
    """Element-level tables (skills, knowledge, abilities, activities...)."""
    specs = [
        ("Skills.txt", "onet-skills", "O*NET Skills", "O*NET Skill Descriptor"),
        ("Knowledge.txt", "onet-knowledge", "O*NET Knowledge", "O*NET Knowledge Domain"),
        ("Abilities.txt", "onet-abilities", "O*NET Abilities", "O*NET Ability"),
        ("Work Activities.txt", "onet-work-activities", "O*NET Work Activities", "O*NET Work Activity"),
        ("Work Styles.txt", "onet-work-styles", "O*NET Work Styles", "O*NET Work Style"),
        ("Work Context.txt", "onet-work-context", "O*NET Work Context", "O*NET Work Context Factor"),
    ]
    files = []
    for fname, coll, category, kind in specs:
        rows = _rows(db, fname)
        if not rows:
            continue
        agg: dict[str, dict] = {}
        for r in rows:
            name = _clean(r.get("Element Name"))
            if not name:
                continue
            eid = _clean(r.get("Element ID"))
            rec = agg.setdefault(eid or name, {"name": name, "id": eid,
                                               "occ": set(), "im": [], })
            code = _clean(r.get("O*NET-SOC Code"))
            if code:
                rec["occ"].add(code)
            if _clean(r.get("Scale ID")).upper() == "IM":
                try:
                    rec["im"].append(float(_clean(r.get("Data Value"))))
                except ValueError:
                    pass
        for rec in agg.values():
            name = rec["name"]
            slug = _unique_slug(name, seen, fresh, coll, rec["id"] or name)
            n_occ = len(rec["occ"])
            imp = (sum(rec["im"]) / len(rec["im"])) if rec["im"] else 0.0
            desc = "%s — %s (O*NET element %s; %d occupations; avg importance %.1f/5)." % (
                name, kind, rec["id"] or "n/a", n_occ, imp)
            steps = [
                "Definition samjho: %s — %s." % (name, kind),
                "Apne kaam ka context set karo (occupation/sector: O*NET element %s)." %
                (rec["id"] or name),
                "Skill ko apply karo: %s — observed/expected behaviour follow karo." % name,
                "Result verify karo; %d occupations me ye descriptor use hota hai." % n_occ,
            ]
            text = _render(slug, name, desc, [name] + name.split(),
                           category, rec["id"], steps,
                           ["O*NET element: %s" % (rec["id"] or "n/a"),
                            "Occupations covered: %d" % n_occ])
            seen[slug.casefold()] = coll
            fresh.add(slug)
            files.append((coll, slug, text))
    return files


def _dwa_collection(db: Path, seen: dict, fresh: set) -> list:
    out = []
    for r in _rows(db, "DWA Reference.txt"):
        title = _clean(r.get("DWA Title"))
        if not title:
            continue
        did = _clean(r.get("DWA ID"))
        iwa = _clean(r.get("IWA ID"))
        slug = _unique_slug(title, seen, fresh, "onet-dwa", did)
        desc = "Detailed work activity: %s (O*NET DWA %s)." % (title, did or "n/a")
        steps = [
            "Task ka scope clear karo: %s." % title,
            "Zaroori inputs/context jama karo (O*NET IWA: %s)." % (iwa or "n/a"),
            "Activity perform karo — %s." % title.rstrip("."),
            "Output verify karo aur quality bar check karo.",
        ]
        text = _render(slug, title, desc, [title] + title.split(),
                       "O*NET Detailed Work Activities", did, steps,
                       ["O*NET DWA: %s" % (did or "n/a"),
                        "Parent IWA: %s" % (iwa or "n/a")])
        seen[slug.casefold()] = "onet-dwa"
        fresh.add(slug)
        out.append(("onet-dwa", slug, text))
    return out


def _tech_collection(db: Path, seen: dict, fresh: set) -> list:
    out = []
    agg: dict[str, dict] = {}
    for r in _rows(db, "Technology Skills.txt"):
        name = _clean(r.get("Example"))
        if not name:
            continue
        rec = agg.setdefault(name, {"name": name, "commodity": _clean(r.get("Commodity Title")),
                                    "hot": False, "demand": False, "occ": 0})
        rec["hot"] = rec["hot"] or _clean(r.get("Hot Technology")).upper() == "Y"
        rec["demand"] = rec["demand"] or _clean(r.get("In Demand")).upper() == "Y"
        rec["occ"] += 1
    for name in sorted(agg):
        rec = agg[name]
        base = _slug(name)
        if base in seen and seen[base] != "onet-tech":
            continue  # already covered by onet-software / esco
        slug = _unique_slug(name, seen, fresh, "onet-tech", name)
        flags = []
        if rec["hot"]:
            flags.append("Hot Technology")
        if rec["demand"]:
            flags.append("In Demand")
        desc = "%s — O*NET technology skill (%s)%s." % (
            name, rec["commodity"] or "software",
            ("; " + ", ".join(flags)) if flags else "")
        desc = desc[:400]
        steps = [
            "Tool ka purpose samjho: %s (%s)." % (name, rec["commodity"] or "software"),
            "Version/compatibility check karo aur install/access setup karo.",
            "Core workflow perform karo: %s ke intended use ke mutabiq." % name,
            "Output verify karo (file/screenshot/result) aur export/backup rakho.",
        ]
        text = _render(slug, name, desc,
                       [name, rec["commodity"], "software", "technology"],
                       "O*NET Technology Skills", rec["commodity"], steps,
                       ["O*NET technology: %s" % name,
                        "Category: %s" % (rec["commodity"] or "software")] +
                       (["Flags: %s" % ", ".join(flags)] if flags else []))
        seen[slug.casefold()] = "onet-tech"
        fresh.add(slug)
        out.append(("onet-tech", slug, text))
    return out


def _task_collection(db: Path, seen: dict, fresh: set, coll: str,
                     category: str, fname: str) -> list:
    out = []
    occs = _occupation_map(db)
    for r in _rows(db, fname):
        task = _clean(r.get("Task"))
        if not task:
            continue
        code = _clean(r.get("O*NET-SOC Code"))
        occ = occs.get(code, "")
        slug = _unique_slug(task, seen, fresh, coll, "%s|%s" % (code, task))
        desc = "%s%s" % (task, (" (O*NET %s: %s)" % (code, occ)) if code else "")
        desc = desc[:400]
        steps = [
            "Task clear karo: %s." % task.rstrip("."),
            "Context: %s." % (occ or code or "O*NET occupation"),
            "Task execute karo — expected output pehle define karo.",
            "Output verify karo; deviation ho to note karo.",
        ]
        text = _render(slug, task.rstrip(".")[:80] or task,
                       desc, [task] + ([occ] if occ else []),
                       category, code, steps,
                       ["Occupation: %s" % (occ or code or "n/a")])
        seen[slug.casefold()] = coll
        fresh.add(slug)
        out.append((coll, slug, text))
    return out


def main(argv: list[str]) -> int:
    check = "--check" in argv
    include_tasks = "--include-tasks" in argv
    db = _db_dir()
    if not (db / "Skills.txt").is_file():
        print("O*NET DB not found. Extract db_30_0_text.zip to data/onet/raw")
        print("or set OKTIMAS_ONET_DB to the extracted folder. Tried:")
        for cand in DB_CANDIDATES:
            if cand:
                print("  - %s" % cand)
        return 2
    seen = _existing_slugs()
    fresh: set[str] = set()
    try:
        files = []
        files += _descriptor_collections(db, seen, fresh)
        files += _dwa_collection(db, seen, fresh)
        files += _tech_collection(db, seen, fresh)
        files += _task_collection(db, seen, fresh, "onet-emerging-tasks",
                                  "O*NET Emerging Tasks", "Emerging Tasks.txt")
        if include_tasks:
            files += _task_collection(db, seen, fresh, "onet-tasks",
                                      "O*NET Tasks", "Task Statements.txt")
    except Exception as exc:  # noqa: BLE001
        print("build failed: %s" % exc)
        return 2

    counts: dict[str, int] = {}
    written = same = stale = 0
    for coll, slug, text in files:
        res = _write(coll, slug, text, check)
        if res == "written":
            written += 1
            counts[coll] = counts.get(coll, 0) + 1
        elif res == "same":
            same += 1
        else:
            stale += 1
    print("onet skills: %d · written %d · unchanged %d · stale %d%s" % (
        len(files), written, same, stale, " (check mode)" if check else ""))
    for coll in sorted(counts):
        print("  %s: +%d" % (coll, counts[coll]))
    if check:
        return 1 if stale else 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
