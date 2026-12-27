# -*- coding: utf-8 -*-
"""Build skills_world/isco-08/ — ILO ISCO-08 unit groups as SKILL.md.

Source: ILO "ISCO-08 EN Structure and definitions" workbook
(https://www.ilo.org/ilostat-files/ISCO/newdocs-08-2021/ISCO-08/),
ILO open access, CC-BY-4.0. Download once and place at data/isco/isco08_defs.xlsx
(or set OKTIMAS_ISCO_XLSX to its path).

Kya banata hai:
  onet-* collections ki tarah, ISCO-08 ke 436 unit groups (4-digit codes) —
  har group ka title, definition, "tasks include" list, included/excluded
  occupations aur notes workbook se.

Dedupe: jo slug skills_world/ me pehle se hai (ESCO / onet-*) skip ho jata hai;
naam clash ho to deterministic 6-char hash suffix. Idempotent: same data -> same
file, `--check` sirf compare karta hai. Stdlib-only (zipfile + ElementTree),
never raises (exit code se batata hai).
"""
from __future__ import annotations

import hashlib
import os
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

BASE = Path(__file__).resolve().parent.parent
OUT = Path(os.environ.get("OKTIMAS_SKILLS_WORLD_DIR") or (BASE / "skills_world"))
COLL = "isco-08"

SOURCE = "ISCO-08 (ILO) — International Standard Classification of Occupations 2008"
LICENSE = "CC-BY-4.0"

XLSX_CANDIDATES = (
    os.environ.get("OKTIMAS_ISCO_XLSX") or "",
    str(BASE / "data" / "isco" / "isco08_defs.xlsx"),
    r"D:/onet_cache/isco/isco08_defs.xlsx",
)

NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"

# Columns workbook me: Level, Code, Title EN, Definition, Tasks include,
# Included occupations, Excluded occupations, Notes
HEADER_KEYS = ("level", "code", "title", "definition", "tasks",
               "included", "excluded", "notes")


def _xlsx_path() -> Path:
    for cand in XLSX_CANDIDATES:
        if not cand:
            continue
        p = Path(cand)
        if p.is_file():
            return p
    return Path(XLSX_CANDIDATES[1])


def _clean(v) -> str:
    return " ".join(str(v or "").replace("\x00", " ").split())


def _col_index(ref: str) -> int:
    letters = "".join(ch for ch in ref if ch.isalpha())
    n = 0
    for ch in letters.upper():
        n = n * 26 + (ord(ch) - 64)
    return max(n - 1, 0)


def _shared_strings(zf: zipfile.ZipFile) -> list:
    if "xl/sharedStrings.xml" not in zf.namelist():
        return []
    root = ET.fromstring(zf.read("xl/sharedStrings.xml"))
    out = []
    for si in root.findall(NS + "si"):
        out.append("".join(t.text or "" for t in si.iter(NS + "t")))
    return out


def _sheets(zf: zipfile.ZipFile) -> list:
    return sorted(n for n in zf.namelist()
                  if re.match(r"xl/worksheets/sheet\d+\.xml$", n))


def _rows(path: Path) -> list:
    """Workbook ki sabse badi sheet -> list[list[str]] (shared + inline strings).

    ILO workbook me ek khali Sheet1 bhi hoti hai, is liye pehli sheet par bharosa
    nahi karte — sab parse karke sab se lambi wali use hoti hai.
    """
    with zipfile.ZipFile(path) as zf:
        shared = _shared_strings(zf)
        names = _sheets(zf)
        if not names:
            raise ValueError("no worksheet in workbook")
        parsed = [(ET.fromstring(zf.read(n)), n) for n in names]
    best_root, best_name, best_n = None, "", -1
    for root, name in parsed:
        n = sum(1 for _ in root.iter(NS + "row"))
        if n > best_n:
            best_root, best_name, best_n = root, name, n
    root = best_root
    rows = []
    for row in root.iter(NS + "row"):
        cells: dict[int, str] = {}
        for c in row.findall(NS + "c"):
            idx = _col_index(c.get("r", "A1"))
            ctype = c.get("t", "")
            if ctype == "inlineStr":
                val = "".join(t.text or "" for t in c.iter(NS + "t"))
            else:
                v = c.find(NS + "v")
                raw = v.text if v is not None else ""
                if ctype == "s":
                    try:
                        val = shared[int(raw)]
                    except (ValueError, IndexError):
                        val = ""
                else:
                    val = raw or ""
            cells[idx] = val
        if not cells:
            rows.append([])
            continue
        width = max(cells) + 1
        rows.append([cells.get(i, "") for i in range(width)])
    return rows


def _records(path: Path) -> list:
    """Header row dhoondo, phir har row ko dict banao."""
    rows = _rows(path)
    header_at = -1
    for i, row in enumerate(rows):
        joined = " ".join(_clean(c).casefold() for c in row)
        if "code" in joined and "title" in joined and "level" in joined:
            header_at = i
            break
    if header_at < 0:
        return []
    header = [_clean(c).casefold() for c in rows[header_at]]
    pos: dict[str, int] = {}
    for key in HEADER_KEYS:
        for j, name in enumerate(header):
            if key in name and key not in pos:
                pos[key] = j
                break
    out = []
    for row in rows[header_at + 1:]:
        get = lambda k: _clean(row[pos[k]]) if k in pos and pos[k] < len(row) else ""
        code, title = get("code"), get("title")
        if not code or not title or not re.fullmatch(r"\d{1,4}", code):
            continue
        out.append({
            "level": get("level"),
            "code": code,
            "title": title,
            "definition": get("definition"),
            "tasks": get("tasks"),
            "included": get("included"),
            "excluded": get("excluded"),
            "notes": get("notes"),
        })
    return out


def _slug(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", str(text).casefold()).strip("-")
    return s[:48] or "occupation"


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
    base = _slug(name)

    def ok(cand: str) -> bool:
        if cand in fresh:
            return False
        return cand not in seen or seen.get(cand) == COLL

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


def _task_steps(tasks: str) -> list:
    """'Tasks include - (a) ... (b) ...' -> numbered steps."""
    if not tasks:
        return []
    text = re.sub(r"\([a-z]\)\s*", "\n", tasks.replace("\r", "\n"))
    text = re.sub(r"(?i)tasks (performed by workers in this .*? usually )?include\s*[:\-–]?", "", text)
    steps = []
    for line in text.split("\n"):
        line = _clean(line)
        line = re.sub(r"^[-\u2013\u2022\s]+", "", line)
        if len(line) < 8:
            continue
        steps.append(line.rstrip(";.,") + ".")
    return steps


def _split_items(section: str) -> list:
    """'Examples: - a - b' / newline list -> ['a', 'b']; codes title ke saath."""
    if not section:
        return []
    text = section.replace("\r", "\n")
    text = re.sub(r"(?i)(examples of the occupations classified here|some related "
                  r"occupations classified elsewhere)\s*:\s*", "", text)
    out: list = []
    for part in re.split(r"\n+|\s+-\s+", text):
        part = _clean(part).strip(" .;-\u2013\u2022 ")
        if not part:
            continue
        if re.fullmatch(r"\d{1,4}", part):
            if out:
                out[-1] = "%s (%s)" % (out[-1], part)
            continue
        out.append(part)
    return out


def _included(section: str) -> list:
    return _split_items(section)


def _keywords(title: str, parents: list, included: list) -> list:
    kw = [title] + [p for p in parents if p] + included[:8]
    kw += re.findall(r"[A-Za-z][A-Za-z\-]{3,}", title)
    seen, out = set(), []
    for k in kw:
        k = _clean(k)
        if k and k.casefold() not in seen:
            seen.add(k.casefold())
            out.append(k.replace(",", " "))
    return out


def _render(rec: dict, slug: str, parents: list, steps: list, included: list) -> str:
    title = rec["title"]
    definition = _clean(rec["definition"])
    desc = (definition or "%s — ISCO-08 unit group %s." % (title, rec["code"]))[:400]
    lines = [
        "---",
        "name: %s" % slug,
        'description: "%s"' % desc.replace('"', "'"),
        "keywords: [%s]" % ", ".join(_keywords(title, parents, included))[:600],
        "category: ISCO-08 Unit Group",
        "source: %s" % SOURCE,
        "license: %s" % LICENSE,
        "---",
        "",
        "# %s" % title,
        "",
        "**ISCO-08 code:** %s · **Parent group:** %s" % (
            rec["code"], parents[-1] if parents else "—"),
        "",
        "**Kab use karo:** Jab kisi job/occupation ke core tasks perform karne hon "
        "jo ISCO-08 unit group %s (%s) me classify hota hai." % (rec["code"], title),
        "",
        "## Definition",
        definition or "_(workbook me definition nahi thi)_",
        "",
        "## Steps",
    ]
    if steps:
        for i, s in enumerate(steps, 1):
            lines.append("%d. %s" % (i, s))
        lines.append("%d. Deliverable verify karo: kaam definition aur tasks ke "
                     "mutabiq hai ya nahi, evidence ke saath check karo." % (len(steps) + 1))
    else:
        lines += [
            "1. Scope clear karo: %s (ISCO-08 %s)." % (title, rec["code"]),
            "2. Required inputs/context jama karo.",
            "3. Task perform karo aur output define karo.",
            "4. Output verify karo.",
        ]
    if included:
        lines += ["", "## Included occupations"]
        lines += ["- %s" % x for x in included]
    excluded = _split_items(rec["excluded"])
    if excluded:
        lines += ["", "## Excluded (kahin aur classify hota hai)"]
        lines += ["- %s" % x for x in excluded]
    if rec["notes"]:
        lines += ["", "## Notes", "- %s" % _clean(rec["notes"])]
    lines += [
        "",
        "## Quality bar",
        "- ISCO-08 definition aur tasks (a)/(b)/(c) ke mutabiq kaam ho.",
        "- Output evidence ke saath verify karo.",
        "- Agar job is group me nahi aata to excluded occupations dekho.",
        "",
        "## Common mistakes",
        "- Similar naam wale doosre unit group me classify kar dena.",
        "- Verification skip karke 'ho gaya' kehna.",
        "",
        "## Tools / assets",
        "- ISCO-08 unit group: %s" % rec["code"],
    ]
    if parents:
        lines.append("- Hierarchy: %s" % " > ".join(parents))
    lines += [
        "- ILO reference: https://isco.ilo.org/",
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
    path = _xlsx_path()
    if not path.is_file():
        print("ISCO-08 workbook not found. Download 'ISCO-08 EN Structure and "
              "definitions.xlsx' to data/isco/ or set OKTIMAS_ISCO_XLSX. Tried:")
        for cand in XLSX_CANDIDATES:
            if cand:
                print("  - %s" % cand)
        return 2
    try:
        records = _records(path)
    except Exception as exc:  # noqa: BLE001
        print("build failed: %s" % exc)
        return 2

    by_code = {r["code"]: r for r in records}
    seen = _existing_slugs()
    fresh: set = set()
    files = []
    skipped = 0
    for rec in records:
        if rec["level"] != "4":
            continue  # sirf unit groups
        code = rec["code"]
        parents = [by_code[code[:n]]["title"] for n in (1, 2, 3) if code[:n] in by_code]
        base = _slug(rec["title"])
        if base in seen and seen.get(base) != COLL:
            skipped += 1
            continue
        slug = _unique_slug(rec["title"], seen, fresh, code)
        steps = _task_steps(rec["tasks"])
        included = _included(rec["included"])
        text = _render(rec, slug, parents, steps, included)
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
    print("isco-08 skills: %d · written %d · unchanged %d · stale %d · "
          "deduped %d%s" % (len(files), written, same, stale, skipped,
                            " (check mode)" if check else ""))
    if check:
        return 1 if stale else 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
